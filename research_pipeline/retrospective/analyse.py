"""Reproduce the aggregate retrospective screen from the existing private PPO bundle."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime, timedelta
import hashlib
import json
from pathlib import Path
from statistics import correlation

HERE = Path(__file__).resolve().parent
LAGS = (0, 7, 14, 21)
X = ("baseline_retail", "baseline_models", "increment_retail", "increment_models")
Y = ("raw_win_rate", "placing_rate", "ppo_pick_rate", "bayesian_win", "bayesian_placing")
VARIANTS = {"51": "50", "52": "50", "53": "30", "54": "30"}


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def window(slate, label):
    year = int(slate[:4])
    start, end = (datetime.strptime(t + " " + str(year), "%b %d %Y").date()
                  for t in label.split(" - "))
    if end < start:
        if slate.endswith("-1"):
            start = start.replace(year=year - 1)
        else:
            end = end.replace(year=year + 1)
    return start, end


def ranks(values):
    order = sorted(values)
    counts = Counter(order)
    first = {v: i for i, v in reversed(list(enumerate(order, 1)))}
    return [first[v] + (counts[v] - 1) / 2 for v in values]


def rho(rows, x, y):
    pairs = [(r[x], r[y]) for r in rows if r[x] is not None and r[y] is not None]
    if len(pairs) < 3:
        return None
    a, b = map(ranks, zip(*pairs))
    return correlation(a, b) if len(set(a)) > 1 and len(set(b)) > 1 else None


def statistics(rows):
    return {
        f"{x}:{y}": {
            "n": sum(r[x] is not None and r[y] is not None for r in rows),
            "rho": rho(rows, x, y),
            "leave_one_team_out": {
                t: rho([r for r in rows if r["team"] != t], x, y)
                for t in sorted({r["team"] for r in rows if r[x] is not None and r[y] is not None})
            },
        }
        for x in X for y in Y
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ppo", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def table(name):
        path = args.ppo / f"ppo_{name}.json"
        payload = path.read_bytes()
        hashes[path.name] = hashlib.sha256(payload).hexdigest()
        return json.loads(payload)["records"]

    reference = {r["ppo_team_id"]: r for r in read(HERE / "reference.csv")}
    carry = {r["ppo_team_id"]: r for r in read(HERE / "carry_review.csv")}
    timeline = read(HERE / "timeline.csv")
    totals = {(r["dataslate_id"], r["isGt"]): r for r in table("event_totals") if r["isClassified"]}
    brackets, cutoffs = [], []
    for anchor in timeline:
        dated = anchor["publication_date"]
        for lag in LAGS:
            shiftable = anchor["evidence_type"] in {"official_balance_announcement", "dated_team_rules_anchor"}
            effective = date.fromisoformat(dated) + timedelta(days=lag) if dated and shiftable else None
            cutoffs.append({**anchor, "lag_days": lag, "assumed_effective_date": effective})
    for (slate, gt), total in sorted(totals.items()):
        start, end = window(slate, total["displayed_date_range"])
        for cut in cutoffs:
            if cut["anchor"] != slate and not (slate == "2026-1" and cut["anchor"] == "2026-1-emergency"):
                continue
            effective = cut["assumed_effective_date"]
            relation = ("source_specific_version_split" if cut["anchor"] == "2026-1-emergency" else
                        "unknown" if effective is None else "cutoff_before_or_on_window_start" if effective <= start
                        else "cutoff_after_window" if effective > end else "window_straddles_cutoff")
            brackets.append({"slate": slate, "cohort": "GT+" if gt else "All Events",
                             "anchor": cut["anchor"], "publication_date": cut["publication_date"],
                             "evidence_type": cut["evidence_type"], "lag_days": cut["lag_days"],
                             "assumed_effective_date": effective, "reported_window_start": start,
                             "reported_window_end": end, "relation": relation,
                             "ppo_exception": "pre-release WCW is included; team-event allocation unavailable" if slate == "2026-4" else "",
                             "ppo_totals_source_id": total["source_id"]})
    write(args.output / "release_timeline.csv", cutoffs)
    write(args.output / "temporal_brackets.csv", brackets)
    outcome = table("rankings")
    win = {(r["dataslate_id"], r["team_id"]): r["bayesian_estimate"]
           for r in table("win_rates") if r["report"] == "intervals" and r["isGt"] and r["isClassified"]}
    place = {(r["dataslate_id"], r["team_id"]): r["bayesian_estimate"]
             for r in table("placing_rates") if r["report"] == "intervals" and r["isGt"] and r["isClassified"]}
    shares = {(r["dataslate_id"], r["team_id"]): r["pick_rate"]
              for r in table("placing_rates") if r["report"] == "rates" and r["isGt"] and r["isClassified"]}
    screen, joined = [], []
    for r in outcome:
        if not r["isClassified"]:
            continue
        slate, key, gt = r["dataslate_id"], r["team_id"], r["isGt"]
        candidate_key = VARIANTS.get(key, key)
        candidate = reference.get(candidate_key)
        review = carry.get(key)
        edition = slate >= "2024-4"
        supported = edition and review and review["first_supported_slate"] <= slate <= review["last_supported_slate"]
        reason = ("prior_edition" if not edition else "version_specific_material_review_required" if key in VARIANTS
                  else "outside_fixed_december_cohort" if candidate is None else "conditional_material_continuity" if supported
                  else "earlier_material_delta_or_scope_unresolved")
        label = "GT+" if gt else "All Events"
        total = totals[slate, gt]
        screen.append({"slate": slate, "cohort": label, "ppo_team_id": key, "ppo_name": r["team_name"],
                       "december_team": candidate["team"] if candidate else None,
                       "selection": reason, "ppo_source_id": r["source_id"]})
        if supported:
            joined.append({"slate": slate, "cohort": label, "team": candidate["team"], "ppo_team_id": key,
                           "assurance": review["assurance"],
                           **{m: int(candidate[m]) if candidate[m] else None for m in X},
                           "raw_win_rate": r["raw_win_rate"], "placing_rate": r["placing_rate"],
                           "ppo_pick_rate": shares.get((slate, key), r["picks"] / total["player_entries"])
                           if gt else r["picks"] / total["player_entries"],
                           "picks": r["picks"], "ppo_entry_denominator": total["player_entries"],
                           "team_games": r["team_games"],
                           "bayesian_win": win.get((slate, key)) if gt else None,
                           "bayesian_placing": place.get((slate, key)) if gt else None,
                           "ppo_source_id": r["source_id"]})
    write(args.output / "population_screen.csv", screen)
    write(args.output / "linked_conditional.csv", joined)
    analyses = {}
    for cohort in ("GT+", "All Events"):
        for slate in ("2026-3", "2026-4", "pooled"):
            full = [r for r in joined if r["cohort"] == cohort and slate in ("pooled", r["slate"])]
            for group, subset in (("all", full), ("50_games", [r for r in full if r["team_games"] >= 50]),
                                  ("documented_points", [r for r in full if r["assurance"] == "documented_point"])):
                analyses[f"{cohort}/{slate}/{group}"] = {
                    "team_slate_rows": len(subset), "unique_teams": len({r["team"] for r in subset}),
                    "metrics": statistics(subset),
                }
    info = {"attribution": "Pretentious Plastic Ops, developed by Eric Basham",
            "primary_lag_days": 14, "lag_invariant_conditionally_linked_rows": len(joined),
            "verified_event_level_rows": 0, "ppo_input_sha256": hashes, "analyses": analyses}
    (args.output / "results.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
