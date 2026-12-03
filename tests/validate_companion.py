"""Validate the approved content against its schema and the embedded Atlas."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://bloodtax.info/"
# IDs from the public educational claims section of the approved evidence ledger.
APPROVED_CLAIMS = {f"CL{number:02}" for number in range(1, 13)}
ACTIVITIES = ["A01", "A01", "A02", "A03", "A04"]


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
    args = parser.parse_args()
    content = read_json(ROOT / "build/missions.json")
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
    hazards = {record["id"] for record in atlas["hazards"]}
    controls = {record["id"] for record in atlas["controls"]}

    if args.ledger:
        ledger = args.ledger.read_text(encoding="utf-8")
        require(
            set(re.findall(r"^\| (CL\d{2}) \|", ledger, re.MULTILINE)) == APPROVED_CLAIMS,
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
    require([m["id"] for m in missions] == [f"M0{i}" for i in range(1, 6)], "Mission order or IDs")
    require([m["jha"]["activityId"] for m in missions] == ACTIVITIES, "Mission activity mapping")
    require([m["id"] for m in missions if m["transitionPrompt"]] == ["M03"], "Transition prompts")

    for mission in missions:
        mission_id = mission["id"]
        jha = mission["jha"]
        responses = mission["responses"]
        require(len({r["id"] for r in responses}) == len(responses) == 3, f"{mission_id}: responses")
        require(set(mission["sourceIds"]) <= sources.keys(), f"{mission_id}: unknown source")
        require(set(mission["claimIds"]) <= APPROVED_CLAIMS, f"{mission_id}: unknown claim")

        activity = activities[jha["activityId"]]
        steps = {step["id"]: step for step in activity["steps"]}
        require(set(jha["taskIds"]) <= steps.keys(), f"{mission_id}: steps outside the activity")
        for field, records in (("hazards", hazards), ("controls", controls)):
            ids = set(jha[field[:-1] + "Ids"])
            mapped = {entry for task in jha["taskIds"] for entry in steps[task][field]}
            require(ids <= records and ids <= mapped, f"{mission_id}: unmapped {field}")

        links = mission["atlasLinks"]
        require(links[0]["id"] == activity["id"], f"{mission_id}: missing activity link")
        for link in links:
            require(link["id"] in routes and link["url"] == BASE + "#" + link["id"], link["url"])

    print(f"Validated {len(missions)} missions, {len(sources)} sources, and Atlas {atlas['version']} mappings.")


if __name__ == "__main__":
    main()
