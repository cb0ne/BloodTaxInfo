"""Produce review tables from a normalized PPO snapshot."""

from collections import defaultdict
from statistics import median


def pct(value):
    return "—" if value is None else f"{value:.1%}"


def percentage_points(value):
    return "—" if value is None else f"{100 * value:.1f} pp"


def midpoint(values):
    observed = [value for value in values if value is not None]
    return median(observed) if observed else None


def ppo_report(data):
    groups = defaultdict(list)
    for row in data["ppo_rankings"]:
        groups[scope(row)].append(row)
    totals = {scope(row): row for row in data["ppo_event_totals"]}
    provenance = data["ppo_public_provenance"]
    timestamps = sorted(row["retrieved_at"] for row in provenance)
    methodology, = {row["methodology_version"] for row in provenance}
    lines = [
        "# Preliminary PPO findings",
        "",
        "*The Cost of Keeping Up* · Draft for review",
        "",
        "Data from Pretentious Plastic Ops, developed by Eric Basham. "
        f"Capture window {timestamps[0]} to {timestamps[-1]} UTC. Methodology `{methodology}`. "
        "[PPO rankings](https://www.pretentiousplasticops.com/stats/rankings)",
        "",
        "## Coverage and sample sizes",
        "",
        "The primary cohort uses PPO's GT+ Events and Classified switches. "
        "GT+ requires at least 16 players and four rounds. The broader All Events selection "
        "requires at least eight players and three rounds. Coverage is reported in PPO's slate buckets.",
        "",
        "| Slate | PPO date label | Events | Player entries | Event games | Ranked team rows |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for key in sorted(totals):
        if key[1:] != (True, True):
            continue
        row = totals[key]
        lines.append(
            f"| {key[0]} | {row['displayed_date_range']} | {row['events']} | "
            f"{row['player_entries']} | {row['event_games']} | {len(groups[key])} |"
        )

    for row in sorted(data["ppo_event_list_coverage"], key=lambda row: row["dataslate_id"]):
        lines.extend([
            "",
            f"The {row['dataslate_id']} All Events list returned {row['listed_events']} events "
            f"with starts from {row['earliest_start']} through {row['latest_start']}. "
            "The date labels above can span a different range.",
        ])
    lines.extend([
        "",
        "Player entries can count the same person at multiple events. Team games use PPO's team-level "
        "denominator and can count opposite sides of one game across team rows.",
        "",
        "## Population and sample-size sensitivity",
        "",
        "Win rates below are unweighted medians across teams with observed rates. Pick counts "
        "are summed across ranked rows. The 50-game threshold is a descriptive sensitivity check.",
        "",
        "| Slate | Events filter | Teams filter | Events | Teams | Ranked picks | Median raw win | "
        "Teams with 50+ games | Median raw win with 50+ games |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for key, rows in sorted(groups.items()):
        if key[0] not in {"2026-3", "2026-4"}:
            continue
        slate, gt, classified = key
        sufficient = [row for row in rows if (row["team_games"] or 0) >= 50]
        events = totals.get(key, {}).get("events", "—")
        picks = sum(row["picks"] for row in rows if row["picks"] is not None)
        lines.append(
            f"| {slate} | {'GT+' if gt else 'All'} | {'Classified' if classified else 'All'} "
            f"| {events} | {len(rows)} | {picks} | {pct(midpoint(row['raw_win_rate'] for row in rows))} "
            f"| {len(sufficient)} | {pct(midpoint(row['raw_win_rate'] for row in sufficient))} |"
        )

    lines.extend([
        "",
        "| Slate | All Events and All Teams rank 1 | GT+ Classified rank 1 (games / picks) | "
        "Highest GT+ Classified pick rate |",
        "|---|---|---|---|",
    ])
    for slate in ("2026-3", "2026-4"):
        broad = next((row for row in groups[slate, False, False] if row["composite_rank"] == 1), None)
        primary_rank = next((row for row in groups[slate, True, True] if row["composite_rank"] == 1), None)
        pick_rows = [row for row in data["ppo_placing_rates"] if scope(row) == (slate, True, True)
                     and row["report"] == "rates" and row["pick_rate"] is not None]
        highest = max((row["pick_rate"] for row in pick_rows), default=None)
        leaders = ", ".join(row["team_name"] for row in pick_rows if row["pick_rate"] == highest)
        primary_label = (f"{primary_rank['team_name']} ({primary_rank['team_games']} / {primary_rank['picks']})"
                         if primary_rank else "—")
        lines.append(
            f"| {slate} | {broad['team_name'] if broad else '—'} | {primary_label} "
            f"| {leaders + ' (' + pct(highest) + ')' if leaders else '—'} |"
        )

    lines.extend([
        "",
        "## Raw performance, adjustment and uncertainty",
        "",
        "Absolute shifts are calculated across team rows with both a raw rate and a Bayesian mean "
        "at the same slate and filter settings. Widths describe PPO's 95% credible intervals.",
        "",
        "| Slate | Outcome | Paired rows | Median absolute shift | Median 95% interval width |",
        "|---|---|---:|---:|---:|",
    ])
    for table, outcome, raw_key in (
        ("ppo_win_rates", "Win", "raw_win_rate"),
        ("ppo_placing_rates", "Placing", "raw_placing_rate"),
    ):
        raw = {(scope(row), row["team_name"]): row[raw_key]
               for row in data[table] if row["report"] == "rates"}
        for key in sorted({scope(row) for row in data[table] if row["report"] == "intervals"}):
            shifted = []
            widths = []
            for row in data[table]:
                if row["report"] != "intervals" or scope(row) != key:
                    continue
                baseline = raw.get((key, row["team_name"]))
                if baseline is not None and row["bayesian_estimate"] is not None:
                    shifted.append(abs(baseline - row["bayesian_estimate"]))
                if row["lower_95"] is not None and row["upper_95"] is not None:
                    widths.append(row["upper_95"] - row["lower_95"])
            lines.append(
                f"| {key[0]} | {outcome} | {len(shifted)} | {percentage_points(midpoint(shifted))} "
                f"| {percentage_points(midpoint(widths))} |"
            )
    lines.extend([
        "",
        "## Missingness",
        "",
    ])
    primary = [row for key, rows in groups.items() if key[1:] == (True, True) for row in rows]
    lines.append(f"Missing cells across {len(primary)} primary ranking rows:")
    lines.append("")
    for field in ("team_id", "composite_rank", "raw_win_rate", "placing_rate", "picks", "team_games"):
        lines.append(f"- `{field}` missing for {sum(row[field] is None for row in primary)} rows.")
    catalogues = defaultdict(set)
    for row in data["ppo_team_ids"]:
        if row["isClassified"]:
            catalogues[row["dataslate_id"]].add(row["team_id"])
    absent = []
    for slate, ids in sorted(catalogues.items()):
        observed = {row["team_id"] for row in groups[slate, True, True]}
        if ids - observed:
            absent.append(f"{slate} ({len(ids - observed)})")
    if absent:
        lines.append(f"- Classified selector IDs with no linked primary ranking row by slate: {', '.join(absent)}.")
    for table, label in (("ppo_win_rates", "win"), ("ppo_placing_rates", "placing")):
        rows = [row for row in data[table] if row["report"] == "intervals"]
        complete = sum(all(row[field] is not None for field in (
            "bayesian_estimate", "lower_95", "upper_95",
        )) for row in rows)
        lines.append(f"- {label.title()} estimates with a complete Bayesian mean and 95% interval: "
                     f"{complete}/{len(rows)} captured interval rows. Interval requests cover Q3 and Q4 2026.")

    matchup_count = len(data["ppo_matchup_sample"])
    lines.append(f"- The matchup sample has {matchup_count} opponent rows for one selected team. "
                 "It covers a single slate and filter combination.")
    lines.extend([
        "",
        "## Interpretation",
        "",
        "PPO composite rank uses a conservative combination of win and placing performance. "
        "The separate win and placing tables preserve raw rates, Bayesian means and credible bounds. "
        "Pick rate measures representation. Raw win rates count ties as half wins and exclude mirrors. "
        "PPO's placing definition awards fractional top placements at a rate of one slot per eight eligible entries.",
        "",
        "The Q4 2026 bucket includes events using WCW rules before the official slate release. "
        "The Q1 2026 selector distinguishes pre- and post-emergency-change versions of Murderwing "
        "and Plague Marines. Aggregates cannot establish how every event was assigned, Classified eligibility "
        "was applied, or how well events cover regions and formats.",
        "",
        "No team-period pair in this pass has a reviewed crosswalk and evidence of both rules and product "
        "equivalence for carrying a modelling-burden tier into an earlier slate. The historical burden "
        "comparison therefore has zero eligible pairs. Worlds results and the Q3 community assessment "
        "remain separate sources. The PPO sample describes competitive outcomes within these filters "
        "and does not establish a causal effect of modelling burden.",
        "",
    ])
    return "\n".join(lines)


def scope(row):
    return row["dataslate_id"], row["isGt"], row["isClassified"]
