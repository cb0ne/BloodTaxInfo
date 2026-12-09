"""Separate dated observations and references for reproducible analysis."""

import json
import math
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from .capture import REPOSITORY, digest, load_json, read_archive, write_json

BASELINE = REPOSITORY / "research" / "cost-of-keeping-up" / "snapshot-v0.6.json"
PPO_RANKINGS = "https://www.pretentiousplasticops.com/stats/rankings"
ATTRIBUTION = "Pretentious Plastic Ops (PPO), developed by Eric Basham"
METRICS = {
    "raw_win_rate", "bayesian_estimate", "uncertainty_lower", "uncertainty_upper",
    "composite_score", "composite_rank", "placing_rate", "pick_rate",
    "entrants", "matches",
}
RATES = METRICS - {"composite_score", "composite_rank", "entrants", "matches"}
KEYS_BY_DATASET = {
    "ppo_factions": {"faction_id", "name"},
    "ppo_dataslates": {"dataslate_id", "name"},
    "ppo_competitive": {"faction_id", "dataslate_id"},
    "ppo_matchups": {"faction_id", "opponent_id", "dataslate_id"},
}
OPTIONAL_FIELDS = {
    "ppo_factions": set(),
    "ppo_dataslates": {"effective_from", "effective_to"},
    "ppo_competitive": METRICS,
    "ppo_matchups": {"raw_win_rate", "matches"},
}


def baseline_datasets(path=BASELINE):
    data = load_json(path)
    date = data["date"]
    source = "cost-of-keeping-up-v" + data["version"]
    records = {
        "teams": [],
        "modelling_burden": [],
        "kit_and_acquisition_requirements": [],
        "product_availability": [],
        "eligibility_and_rotation": [],
        "historical_change_events": [],
        "historical_worlds": [],
        "community_tiers": [],
        "observation_periods": [
            {"id": "worlds-2026", "source": "worlds", "from": data["worlds"]["startDate"], "through": data["worlds"]["endDate"]},
            {"id": "q3-2026", "source": "community", "observed_on": data["q3"]["date"]},
            {"id": source, "source": "blood-tax", "observed_on": date},
        ],
        "source_provenance": [{
            "id": source,
            "observed_on": date,
            "input": path.name,
            "methodology_version": data["version"],
            "sha256": digest(path.read_bytes()),
            "sources": data["sources"],
        }],
    }
    armageddon = data["armageddon"]
    records["historical_change_events"].append({
        "id": "armageddon-launch", "event_type": "announced_launch", "status": "projected",
        "recorded_on": date, "projected_for": armageddon["projectedLaunch"], "source": source,
    })
    for team_id, team in data["teams"].items():
        observation = {"team_id": team_id, "observed_on": date, "source": source}
        records["teams"].append({"team_id": team_id, "name": team["name"], "family": team["family"]})
        records["modelling_burden"].append({
            **observation, "tier": team["buildTier"], "rationale": team["rationale"],
            "confidence": team["evidence"]["confidence"], "evidence": team["evidence"],
        })
        records["kit_and_acquisition_requirements"].append({
            **observation, "source_rationale": team["rationale"],
            "scope": "v0.6 build-review rationale; kit counts and acquisition requirements are not independently coded",
        })
        outlook = armageddon["records"][team_id]
        access = outlook["acquisitionObservation"]
        records["product_availability"].append({
            "team_id": team_id, "recorded_on": date, "source": source,
            "observation": None if access == "Not audited" else access,
        })
        records["eligibility_and_rotation"].append({
            "team_id": team_id, "recorded_on": date, "source": source,
            "cohort": outlook["cohort"], "projected_months": armageddon["cohorts"][outlook["cohort"]],
            "status": "projected", "reference_date": armageddon["projectedLaunch"],
        })
        if team_id in data["worlds"]["records"]:
            records["historical_worlds"].append({
                "team_id": team_id, "period_id": "worlds-2026", "source": source,
                **data["worlds"]["records"][team_id],
            })
        if team_id in data["q3"]["overallTiers"]:
            records["community_tiers"].append({
                "team_id": team_id, "period_id": "q3-2026", "source": source,
                "tier": data["q3"]["overallTiers"][team_id],
            })
    return records


def json_pointer(value, pointer):
    if pointer == "":
        return value
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise ValueError("Use JSON pointers for record locations")
    for part in pointer[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not key.isascii() or not key.isdecimal() or (key != "0" and key.startswith("0")):
                raise ValueError(f"Invalid array index in pointer: {pointer}")
            value = value[int(key)]
        else:
            value = value[key]
    return value


def ppo_id(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
        raise ValueError("PPO IDs must be nonempty source strings or integers")
    return str(value)


def valid_metric(field, value):
    if value is None:
        return True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        if not math.isfinite(value):
            return False
    except OverflowError:
        return False
    if field in RATES:
        return 0 <= value <= 1
    if field in {"composite_rank", "entrants", "matches"}:
        minimum = 1 if field == "composite_rank" else 0
        return isinstance(value, int) and value >= minimum
    return True


def normalize_ppo(archive, mapping):
    manifest, payloads = read_archive(archive)
    methodology = mapping["methodology_version"]
    if not isinstance(methodology, str) or not methodology.strip():
        raise ValueError("Name the methodology used for field mapping")
    records = {name: [] for name in KEYS_BY_DATASET}
    sources = {row["id"]: row for row in manifest["responses"]}
    source_requests = {row["id"]: row for row in manifest["requests"]}
    source_ids = {
        key: "ppo:" + digest(
            json.dumps([source_requests[key]["url"], source["retrieved_at"], source["sha256"]]).encode("utf-8")
        )[:24]
        for key, source in sources.items()
    }
    keys = {name: set() for name in records}
    for spec in mapping["datasets"]:
        dataset = spec["dataset"]
        request_id = spec["request"]
        fields = spec["fields"]
        required = KEYS_BY_DATASET[dataset]
        if not required <= fields.keys() or not fields.keys() <= required | OPTIONAL_FIELDS[dataset]:
            raise ValueError(f"{dataset}: missing or unrecognised fields")
        if dataset in {"ppo_competitive", "ppo_matchups"} and not fields.keys() & METRICS:
            raise ValueError(f"{dataset}: declare at least one measured field")
        percent_fields = set(spec.get("percent_fields", []))
        if not percent_fields <= RATES & fields.keys():
            raise ValueError(f"{dataset}: unknown percentage fields")
        rows = json_pointer(payloads[request_id], spec["records"])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError(f"{dataset}: expected an array of JSON objects")
        for row in rows:
            values = {field: json_pointer(row, pointer) for field, pointer in fields.items()}
            for field, value in values.items():
                if field.endswith("_id"):
                    values[field] = ppo_id(value)
                elif field == "name" and (not isinstance(value, str) or not value.strip()):
                    raise ValueError(f"{dataset}: empty name")
                elif field in {"effective_from", "effective_to"} and value is not None:
                    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
                        raise ValueError(f"{dataset}: expected an ISO calendar date")
                elif field in METRICS:
                    if field in percent_fields and isinstance(value, (int, float)) and not isinstance(value, bool):
                        value = values[field] = value / 100
                    if not valid_metric(field, value):
                        raise ValueError(f"{dataset}: invalid {field}")
            start, end = values.get("effective_from"), values.get("effective_to")
            if start is not None and end is not None and start > end:
                raise ValueError(f"{dataset}: effective dates out of order")
            lower, upper = values.get("uncertainty_lower"), values.get("uncertainty_upper")
            if lower is not None and upper is not None and lower > upper:
                raise ValueError(f"{dataset}: uncertainty bounds out of order")
            identity_fields = required - {"name"}
            identity = tuple(values[key] for key in sorted(identity_fields))
            if dataset in {"ppo_competitive", "ppo_matchups"}:
                identity += (source_ids[request_id],)
            if identity in keys[dataset]:
                raise ValueError(f"{dataset}: duplicate record {identity}")
            keys[dataset].add(identity)
            records[dataset].append({
                **values, "source_id": source_ids[request_id], "retrieved_at": sources[request_id]["retrieved_at"],
            })

    factions = {row["faction_id"] for row in records["ppo_factions"]}
    dataslates = {row["dataslate_id"] for row in records["ppo_dataslates"]}
    for row in records["ppo_competitive"] + records["ppo_matchups"]:
        if row["dataslate_id"] not in dataslates or row["faction_id"] not in factions:
            raise ValueError("Competitive statistics refer to an unknown faction or dataslate")
        if row.get("opponent_id", row["faction_id"]) not in factions:
            raise ValueError("Matchup refers to an unknown opponent")
    mapping_sha256 = digest(json.dumps(mapping, sort_keys=True).encode("utf-8"))
    records["ppo_provenance"] = [
        {
            **source_requests[key], **record, "id": source_ids[key], "request_id": key,
            "attribution": ATTRIBUTION, "rankings_url": PPO_RANKINGS,
            "methodology_version": methodology, "mapping_sha256": mapping_sha256,
        }
        for key, record in sources.items()
    ]
    return records


def write_bundle(output, records):
    output = output.resolve()
    if output.is_relative_to(REPOSITORY):
        raise ValueError("Write analytical bundles outside the public checkout for review")
    if output.exists():
        raise FileExistsError(f"Use a new output directory: {output}")
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".research-", dir=output.parent) as temporary:
        stage = Path(temporary) / "bundle"
        stage.mkdir(mode=0o700)
        for name, rows in records.items():
            write_json(stage / (name + ".json"), {"schema_version": 1, "records": rows})
        stage.rename(output)
