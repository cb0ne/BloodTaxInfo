"""Generate the versioned frontend dataset and a portable HTML rendering."""
import argparse
import base64
import csv
import hashlib
import json
import subprocess
from urllib.parse import urlparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "5cc39a176891114ba9a8feb5b890d4e538b7fd12"
REPO = "https://github.com/cb0ne/BloodTaxInfo"
PREFIX = "research_pipeline/"
REFERENCE = "retrospective/reference.csv"
GATE = "calibration/gate3c/REVIEW.md"


def source_url(path):
    return f"{REPO}/blob/{SOURCE}/{PREFIX}{path}"


def read_source(path):
    return subprocess.check_output(
        ["git", "show", f"{SOURCE}:{PREFIX}{path}"], cwd=ROOT, text=True
    )


def read_table(path):
    rows = list(csv.DictReader(read_source(path).splitlines()))
    indexed = {row["team"]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"Duplicate display name in {path}")
    return indexed


def number(raw):
    return int(raw) if raw else None


def measurement(row, field, status, scope=None):
    value = number(row[field])
    lower = number(row[field + "_lo"])
    upper = number(row.get(field + "_hi", ""))
    return {
        "value": value,
        "status": status,
        "lowerBound": lower if value is None else None,
        "upperBound": upper if value is None else None,
        "scope": scope if value is None else None,
        "origin": field,
    }


def dataset(audit_path):
    reference = read_table(REFERENCE)
    with audit_path.open(encoding="utf-8-sig", newline="") as stream:
        audit = list(csv.DictReader(stream))
    candidates = [row for row in audit if row["companion_listing_verified"] == "listed"]
    if len(candidates) != 26 or {row["team"] for row in candidates} != reference.keys():
        raise ValueError("Expected the 26 known Classified candidates in the original audit")
    if {row["audit_version"] for row in audit} != {"1.0.0"}:
        raise ValueError("Expected audit version 1.0.0")
    if sum(row["provisional_tier"] in ("S", "A", "B", "C", "D") for row in candidates) != 23:
        raise ValueError("Expected 23 provisional point classifications")
    if {row["team"] for row in candidates if row["tier_bound"] == "D_if_bound_holds"} != {
        "Angels of Death", "Blades of Khaine", "Inquisitorial Agents",
    }:
        raise ValueError("Unexpected conditional D cohort")

    teams = []
    for row in sorted(candidates, key=lambda row: row["team"]):
        name = row["team"]
        ids = reference[name]
        measures = {}
        for unit in ("retail", "models"):
            baseline = f"baseline_{unit}"
            coverage = f"dmcc_{unit}"
            increment = f"increment_{unit}"
            scope = "Named acquisition route" if unit == "retail" else "Rules only"
            measures[unit] = {
                "baseline": measurement(row, baseline, row[baseline + "_status"]),
                "coverage": measurement(row, coverage, row[coverage + "_status"], scope),
                "additional": measurement(row, increment, row[coverage + "_status"], scope),
            }
        teams.append({
            "id": ids["ppo_key"],
            "ppoTeamId": int(ids["ppo_team_id"]),
            "name": name,
            "observationDate": row["observation_date"],
            "audit": row,
            "measurements": measures,
            "eligibility": {"source": row["companion_source"], "status": row["effective_eligibility"]},
            "sources": {
                "rules": row["rules_url"],
                "productOrBuild": row["product_or_build_url"],
                "additional": [url.strip() for url in row["additional_sources"].split("|") if url.strip()],
            },
        })
    return {
        "schemaVersion": 2,
        "datasetVersion": "1.0.0",
        "researchVersion": "DMCC v1.0.0",
        "provenance": {
            "auditFile": audit_path.name,
            "auditSha256": hashlib.sha256(audit_path.read_bytes()).hexdigest(),
            "auditRowCount": len(audit),
            "branch": "research/dmcc-ppo-final",
            "commit": SOURCE,
            "reference": source_url(REFERENCE),
            "method": source_url(GATE),
            "findings": source_url("retrospective/FINAL_REVIEW.md"),
        },
        "teams": teams,
    }


def presentation_assets(team_ids):
    screened = "retrospective/final-results/screened.csv"
    results = "retrospective/final-results/spearman.csv"
    rows = [
        row for row in csv.DictReader(read_source(screened).splitlines())
        if row["cohort"] == "GT+ Classified"
    ]
    provenance = json.loads(read_source("retrospective/final-results/provenance.json"))
    photos = json.loads((HERE / "team-photos.json").read_text())
    for team_id, photo in photos.items():
        path = (HERE / "photos" / photo["file"]).resolve()
        types = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
        if team_id not in team_ids or path.parent != HERE / "photos" or path.suffix.lower() not in types:
            raise ValueError(f"Invalid photo for {team_id}")
        if not all(photo[field].strip() for field in ("credit", "rights", "alt")):
            raise ValueError(f"Incomplete photo attribution for {team_id}")
        if photo.get("source") and urlparse(photo["source"]).scheme != "https":
            raise ValueError(f"Photo source must be HTTPS for {team_id}")
        contents = base64.b64encode(path.read_bytes()).decode("ascii")
        photo["image"] = f"data:image/{types[path.suffix.lower()]};base64,{contents}"
    return {
        "ppo": {
            "rows": rows,
            "provenance": provenance,
            "screened": source_url(screened),
            "results": source_url(results),
        },
        "photos": photos,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, help="regenerate the dataset from the original audit CSV")
    parser.add_argument("--check", action="store_true", help="verify committed outputs")
    args = parser.parse_args()
    dataset_file = HERE / "dmcc-v1.0.0.json"
    raw = (json.dumps(dataset(args.audit), ensure_ascii=False, indent=2) if args.audit
           else dataset_file.read_text().rstrip("\n"))
    presentation = presentation_assets({team["id"] for team in json.loads(raw)["teams"]})
    html = (HERE / "page.html").read_text()
    for token, content in {
        "STYLE": (HERE / "styles.css").read_text(),
        "DATA": raw.replace("<", "\\u003c"),
        "PRESENTATION": json.dumps(presentation, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "APP": (HERE / "explorer.js").read_text(),
    }.items():
        html = html.replace(f"<!-- {token} -->", content)
    for name, content in {"dmcc-v1.0.0.json": raw + "\n", "index.html": html}.items():
        target = HERE / name
        if args.check:
            if target.read_text() != content:
                raise SystemExit(f"Stale generated file: {name}")
        else:
            target.write_text(content)


if __name__ == "__main__":
    main()
