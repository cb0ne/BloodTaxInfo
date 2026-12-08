"""Validate the approved content against its schema and the embedded Atlas."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://bloodtax.info/"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def https_url(url):
    parts = urlsplit(url)
    require(
        parts.scheme == "https" and parts.hostname and parts.username is None
        and parts.password is None,
        f"Invalid HTTPS destination: {url}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ledger", type=Path,
        help="Compare references and external URLs with the approved evidence ledger",
    )
    parser.add_argument("--content", type=Path, default=ROOT / "build/missions.json")
    args = parser.parse_args()
    content = read_json(args.content)
    approved_claims = set(read_json(ROOT / "tests/approved-claims.json"))
    schema = read_json(ROOT / "tests/missions.schema.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(content)

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    atlas = json.loads(re.search(
        r'<script type="application/json" id="core">(.*?)</script>', html, re.DOTALL,
    )[1])
    require(content["atlasVersion"] == atlas["version"], "Review Atlas version drift")
    activities = {activity["id"]: activity for activity in atlas["activities"]}
    evidence = {record["id"]: record for record in atlas["evidence"]}
    routes = {
        record["id"] for group in ("activities", "hazards", "tools") for record in atlas[group]
    }
    hazards = {record["id"]: record["name"] for record in atlas["hazards"]}
    controls = {record["id"]: record["name"] for record in atlas["controls"]}
    require(content["activityLabels"].keys() <= activities.keys(), "Unknown activity label ID")
    require(content["activityContexts"].keys() == content["activityLabels"].keys(),
            "Activity context IDs must match activity labels")
    for field, labels in (("hazardLabels", hazards), ("controlLabels", controls)):
        for record_id, label in content[field].items():
            require(labels.get(record_id) == label, f"{record_id}: {field} differs from the Atlas")

    if args.ledger:
        ledger = args.ledger.read_text(encoding="utf-8")
        require(
            set(re.findall(r"^\| (CL\d{2}) \|", ledger, re.MULTILINE)) == approved_claims,
            "Review claims against the approved ledger",
        )

    sources = content["sources"]
    for source_id, source in sources.items():
        url = source["url"]
        https_url(url)
        if source_id.startswith("E"):
            require(source_id in evidence and url == BASE + "#" + source_id, source_id)
            https_url(evidence[source_id]["source"])
        else:
            require(urlsplit(url).hostname != "bloodtax.info", f"{source_id} must be external")
            if args.ledger:
                require(
                    re.search(rf"^\| {source_id} \| .*\({re.escape(url)}\)", ledger, re.MULTILINE),
                    f"{source_id} URL differs from the ledger",
                )

    missions = content["missions"]
    require(len({m["id"] for m in missions}) == len(missions), "Duplicate mission ID")

    for mission in missions:
        mission_id = mission["id"]
        jha = mission["jha"]
        responses = mission["responses"]
        require(len({r["id"] for r in responses}) == len(responses), f"{mission_id}: responses")
        require(set(mission["sourceIds"]) <= sources.keys(), f"{mission_id}: unknown source")
        require(set(mission["claimIds"]) <= approved_claims, f"{mission_id}: unknown claim")

        require(jha["activityId"] in content["activityLabels"], f"{mission_id}: missing activity label")
        require(set(jha["hazardIds"]) <= content["hazardLabels"].keys(), f"{mission_id}: missing hazard label")
        selected_controls = set(mission["debriefControlIds"])
        require(selected_controls <= set(jha["controlIds"]), f"{mission_id}: controls outside the mission")
        require(selected_controls <= content["controlLabels"].keys(), f"{mission_id}: missing control label")

        activity = activities[jha["activityId"]]
        steps = {step["id"]: step for step in activity["steps"]}
        require(set(jha["taskIds"]) <= steps.keys(), f"{mission_id}: steps outside the activity")
        require(
            mission["prepareGuide"]["url"] in {BASE + "#" + task for task in jha["taskIds"]},
            f"{mission_id}: prepare guide must lead to a mapped step",
        )
        for field, records in (("hazards", hazards), ("controls", controls)):
            ids = set(jha[field[:-1] + "Ids"])
            mapped = {entry for task in jha["taskIds"] for entry in steps[task][field]}
            require(ids <= records.keys() and ids <= mapped, f"{mission_id}: unmapped {field}")

        links = mission["atlasLinks"]
        require(links[0]["id"] == activity["id"], f"{mission_id}: missing activity link")
        for link in links:
            require(link["id"] in routes and link["url"] == BASE + "#" + link["id"], link["url"])

    print(f"Validated {len(missions)} missions, {len(sources)} sources, and Atlas {atlas['version']} mappings.")


if __name__ == "__main__":
    main()
