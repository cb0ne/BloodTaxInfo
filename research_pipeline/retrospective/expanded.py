"""Compare nested quarterly DMCC continuity specifications."""
import argparse
import hashlib
import json
from pathlib import Path

from analyse import HERE, X, Y, read, rho, write

SLATES = ("2026-3", "2026-4")
SPECS = ("restricted", "evidence_supported", "broad")
ATTRIBUTIONS = (
    "documented_equivalence", "supported_inference", "assumed_continuity",
    "material_incompatibility", "unresolved_conflict",
)


def decisions(path, reference):
    records = read(path)
    matrix = {}
    for r in records:
        key = r["slate"], r["team"]
        if key in matrix or key[0] not in SLATES or key[1] not in reference:
            raise ValueError(f"Unexpected or duplicate decision {key}")
        for field in X:
            if r[field] not in ATTRIBUTIONS:
                raise ValueError(f"Invalid attribution for {key}, {field}: {r[field]}")
        if r["autumn_log"] not in {"yes", "no"}:
            raise ValueError(f"Invalid autumn-log designation for {key}")
        matrix[key] = r
    expected = {(s, t) for s in SLATES for t in reference}
    if expected != matrix.keys():
        raise ValueError(f"Incomplete decision matrix: {sorted(expected - matrix.keys())}")
    return matrix


def allowed(specification, label, log, restricted):
    if label in {"material_incompatibility", "unresolved_conflict"}:
        return False
    if restricted:
        return True
    if specification == "restricted":
        return False
    if specification == "evidence_supported":
        return log and label in {"documented_equivalence", "supported_inference"}
    return True


def pair_summary(rows, x, y):
    complete = [r for r in rows if r[x] is not None and r[y] is not None]
    teams = sorted({r["team"] for r in complete})
    loo = {t: rho([r for r in complete if r["team"] != t], x, y) for t in teams}
    defined = [v for v in loo.values() if v is not None]
    return {
        "n": len(complete), "unique_teams": len(teams), "teams": " | ".join(teams),
        "rho": rho(complete, x, y),
        "loo_min": min(defined) if defined else None, "loo_max": max(defined) if defined else None,
        "loo_defined": len(defined), "leave_one_team_out": json.dumps(loo, sort_keys=True),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ppo", type=Path)
    parser.add_argument("matrix", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def table(name):
        p = args.ppo / f"ppo_{name}.json"
        raw = p.read_bytes()
        hashes[p.name] = hashlib.sha256(raw).hexdigest()
        return [r for r in json.loads(raw)["records"]
                if r["dataslate_id"] in SLATES and r["isClassified"]]

    reference = {r["team"]: r for r in read(HERE / "reference.csv")}
    ids = {r["ppo_team_id"]: r for r in reference.values()}
    measurement = {r.pop("team"): r for r in read(HERE / "measurement_evidence.csv")}
    matrix = decisions(args.matrix, reference)
    restricted = {(r["slate"], r["team"]) for r in read(HERE / "results/linked_conditional.csv")}
    ranked = table("rankings")
    totals = {(r["dataslate_id"], r["isGt"]): r["player_entries"] for r in table("event_totals")}
    win = {(r["dataslate_id"], r["team_id"]): r["bayesian_estimate"]
           for r in table("win_rates") if r["isGt"] and r["report"] == "intervals"}
    place = {(r["dataslate_id"], r["team_id"]): r["bayesian_estimate"]
             for r in table("placing_rates") if r["isGt"] and r["report"] == "intervals"}
    picks = {(r["dataslate_id"], r["team_id"]): r["pick_rate"]
             for r in table("placing_rates") if r["isGt"] and r["report"] == "rates"}
    primary = []
    for result in ranked:
        ref = ids.get(result["team_id"])
        if ref is None:
            continue
        slate, gt = result["dataslate_id"], result["isGt"]
        key = slate, ref["team"]
        flag = matrix[key]
        outcome_key = slate, result["team_id"]
        original_entries = totals[slate, gt]
        for spec in SPECS:
            values = {
                x: int(ref[x]) if ref[x] and allowed(spec, flag[x], flag["autumn_log"] == "yes",
                                                     key in restricted) else None
                for x in X
            }
            primary.append({
                "specification": spec, "slate": slate, "cohort": "GT+ Classified" if gt else "All Events Classified",
                "team": ref["team"], "ppo_team_id": result["team_id"],
                "dmcc_evidence": ref["audit_evidence_status"], **measurement[ref["team"]], **values,
                **{x + "_historical_attribution": flag[x] for x in X},
                "raw_win_rate": result["raw_win_rate"], "placing_rate": result["placing_rate"],
                "ppo_pick_rate": (picks.get(outcome_key, result["picks"] / original_entries)
                                  if gt else result["picks"] / original_entries),
                "bayesian_win": win.get(outcome_key) if gt else None,
                "bayesian_placing": place.get(outcome_key) if gt else None,
                "games": result["team_games"], "picks": result["picks"],
                "ppo_entry_denominator": original_entries, "ppo_source_id": result["source_id"],
            })
    write(args.output / "screened.csv", [r for r in primary if any(r[x] is not None for x in X)])
    summary = []
    for spec in SPECS:
        for cohort in ("GT+ Classified", "All Events Classified"):
            for slate in (*SLATES, "pooled"):
                group = [r for r in primary if r["specification"] == spec and r["cohort"] == cohort
                         and slate in ("pooled", r["slate"])]
                for cut, subset in (
                    ("all", group), ("at_least_50_games", [r for r in group if r["games"] >= 50]),
                    ("documented_dmcc_points", [{
                        **r, **{x: r[x] if r[f"baseline_{x.rsplit('_', 1)[1]}_status"] == "documented_point"
                              and (not x.startswith("increment") or
                                   r[f"dmcc_{x.rsplit('_', 1)[1]}_status"] == "documented_point")
                              else None for x in X},
                    } for r in group]),
                ):
                    for x in X:
                        for y in Y:
                            result = pair_summary(subset, x, y)
                            summary.append({"specification": spec, "slate": slate, "cohort": cohort,
                                            "restriction": cut, "dmcc_variable": x, "outcome": y, **result})
    write(args.output / "spearman.csv", summary)
    (args.output / "provenance.json").write_text(json.dumps({
        "attribution": "Pretentious Plastic Ops, developed by Eric Basham",
        "primary_lag_days": 14, "ppo_input_sha256": hashes,
        "matrix_sha256": hashlib.sha256(args.matrix.read_bytes()).hexdigest(),
        "dmcc_reference_sha256": hashlib.sha256((HERE / "reference.csv").read_bytes()).hexdigest(),
        "pooled_sensitivity": "Leave one team out across both quarters",
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
