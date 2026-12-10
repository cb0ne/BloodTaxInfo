"""Generate the versioned frontend dataset and a portable HTML rendering."""
import argparse
import csv
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "5cc39a176891114ba9a8feb5b890d4e538b7fd12"
REPO = "https://github.com/cb0ne/BloodTaxInfo"
PREFIX = "research_pipeline/"
REFERENCE = "retrospective/reference.csv"
EVIDENCE = "retrospective/measurement_evidence.csv"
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


def measurement(value, status, origin, **metadata):
    return {"value": value, "status": status, "origin": origin, **metadata}


def number(raw):
    return int(raw) if raw else None


def dataset():
    reference = read_table(REFERENCE)
    evidence = read_table(EVIDENCE)
    contexts = json.loads((HERE / "context.json").read_text())
    if reference.keys() != evidence.keys() or len(reference) != 26:
        raise ValueError("Expected matching source rows for 26 candidates")
    if len({r["ppo_key"] for r in reference.values()}) != len(reference):
        raise ValueError("Expected unique source team keys")
    if "| Blades of Khaine | null | null (rules-only 8 → 21" not in read_source(GATE):
        raise ValueError("The cited Blades rules-only floor changed")

    teams = []
    for name, row in reference.items():
        key = row["ppo_key"]
        measures = {}
        for unit in ("retail", "models"):
            baseline = number(row[f"baseline_{unit}"])
            extra = number(row[f"increment_{unit}"])
            baseline_status = evidence[name][f"baseline_{unit}_status"]
            dmcc_status = evidence[name][f"dmcc_{unit}_status"]
            total = None
            if baseline is not None and extra is not None and dmcc_status.endswith("_point"):
                total = baseline + extra
            coverage_origin = "baseline_plus_increment" if total is not None else REFERENCE
            coverage = measurement(total, dmcc_status, coverage_origin)
            increment = measurement(extra, dmcc_status, REFERENCE)
            if key == "blades_of_khaine" and unit == "models":
                coverage.update(lowerBound=21, origin=GATE, scope="Rules only")
                increment.update(lowerBound=21 - baseline, origin=GATE, scope="Rules only")
            measures[unit] = {
                "baseline": measurement(baseline, baseline_status, REFERENCE),
                "coverage": coverage,
                "additional": increment,
            }
        note = contexts.get(key)
        teams.append({
            "id": key,
            "ppoTeamId": int(row["ppo_team_id"]),
            "name": name,
            "observationDate": row["observation_date"],
            "auditEvidenceStatus": row["audit_evidence_status"],
            "eligibility": {"label": "December Classified candidate", "source": row["companion_source"]},
            "measurements": measures,
            "sources": {"rules": row["rules_url"], "productOrBuild": row["product_or_build_url"]},
            "constraint": {"text": note[0], "source": source_url(note[1])} if note else None,
        })
    return {
        "schemaVersion": 1,
        "datasetVersion": "1.0.0",
        "researchVersion": "DMCC v1.0.0",
        "provenance": {
            "branch": "research/dmcc-ppo-final",
            "commit": SOURCE,
            "reference": source_url(REFERENCE),
            "evidence": source_url(EVIDENCE),
            "method": source_url(GATE),
            "findings": source_url("retrospective/FINAL_REVIEW.md"),
        },
        "teams": teams,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed outputs")
    args = parser.parse_args()
    raw = json.dumps(dataset(), ensure_ascii=False, indent=2)
    html = (HERE / "page.html").read_text()
    for token, content in {
        "STYLE": (HERE / "styles.css").read_text(),
        "DATA": raw.replace("<", "\\u003c"),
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
