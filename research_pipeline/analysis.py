"""Descriptive, faction-level baseline calculations for review."""

from collections import Counter, defaultdict
from math import sqrt
from statistics import mean

BURDEN = dict(zip("SABCD", range(5)))
STRENGTH = dict(zip("DCBAS", range(5)))


def ranks(values):
    ordered = sorted(enumerate(values), key=lambda pair: pair[1])
    results = [0.0] * len(ordered)
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and ordered[end][1] == ordered[start][1]:
            end += 1
        for index, _ in ordered[start:end]:
            results[index] = (start + end + 1) / 2
        start = end
    return results


def spearman(pairs):
    pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
    if len(pairs) < 3:
        return len(pairs), None
    xs, ys = zip(*pairs)
    left, right = ranks(xs), ranks(ys)
    center = mean(left)
    left = [value - center for value in left]
    right = [value - center for value in right]
    spread = sqrt(sum(value**2 for value in left) * sum(value**2 for value in right))
    return len(pairs), sum(x * y for x, y in zip(left, right)) / spread if spread else None


def baseline_findings(data):
    teams = {team["team_id"]: team for team in data["teams"]}
    burdens = {row["team_id"]: row for row in data["modelling_burden"]}
    community = {row["team_id"]: STRENGTH[row["tier"]] for row in data["community_tiers"]}
    rows = []
    for result in data["historical_worlds"]:
        team_id = result["team_id"]
        rows.append({
            **result, **teams[team_id], **burdens[team_id],
            "burden": BURDEN[burdens[team_id]["tier"]], "q3": community.get(team_id),
        })

    groups = {
        "All Worlds factions": rows,
        "At least 5 entrants": [row for row in rows if row["entrants"] >= 5],
        "Moderate-confidence classification": [row for row in rows if row["confidence"] == "Moderate"],
    }
    results = {}
    for group, members in groups.items():
        results[group] = {
            "Burden · win rate": spearman((row["burden"], row["winPercent"]) for row in members),
            "Burden · representation": spearman((row["burden"], row["entrants"]) for row in members),
            "Burden · Q3 overall": spearman((row["burden"], row["q3"]) for row in members),
            "Q3 overall · win rate": spearman((row["q3"], row["winPercent"]) for row in members),
        }

    by_family = defaultdict(list)
    for row in rows:
        by_family[row["family"]].append(row)
    astartes = by_family["Loyalist Astartes"] + by_family["Heretic Astartes"]
    by_family["Combined Astartes groups"] = astartes
    family = {
        name: {
            "teams": len(members),
            "classified_c_or_d": sum(row["tier"] in "CD" for row in members),
            "entrants": sum(row["entrants"] for row in members),
            "qualified": sum(row["bracket"] for row in members),
        }
        for name, members in by_family.items()
    }
    return {
        "factions": len(rows),
        "entrants": sum(row["entrants"] for row in rows),
        "qualifiers": sum(row["bracket"] for row in rows),
        "snapshot_confidence": Counter(row["confidence"] for row in burdens.values()),
        "worlds_confidence": Counter(row["confidence"] for row in rows),
        "availability_notes": sum(row["observation"] is not None for row in data["product_availability"]),
        "projected_horizons": Counter(row["projected_months"] for row in data["eligibility_and_rotation"]),
        "spearman": results, "family": family,
    }


def baseline_report(results):
    lines = [
        "# The Cost of Keeping Up — preliminary review",
        "",
        "## Scope",
        "",
        "Historical v0.6 baseline using the 8 December 2026 research snapshot. This report contains no PPO estimates. It supplies a reference for a separate PPO analysis.",
        "",
        f"The Worlds reporting covers {results['factions']} factions, {results['entrants']} entrants and {results['qualifiers']} qualifiers. "
        "The full v0.6 study frame has 36 teams, including three without Worlds records. Q3 is one author's overall 8 October 2026 evaluation. "
        "The modelling classifications are provisional, and the Worlds results do not identify which builds players used.",
        "",
        "## Historical associations",
        "",
        "Spearman rank correlations use average ranks for ties and pairwise available observations. Burden increases from S to D. Q3 strength increases from D to S. Representation uses entrant counts. Each faction has equal weight.",
        "",
        "| Subset | Burden and win rate | Burden and representation | Burden and Q3 | Q3 and win rate |",
        "|---|---:|---:|---:|---:|",
    ]
    for group, comparisons in results["spearman"].items():
        cells = [f"{rho:+.3f} (n={n})" if rho is not None else f"Unavailable (n={n})" for n, rho in comparisons.values()]
        lines.append("| " + " | ".join([group, *cells]) + " |")
    lines += [
        "",
        "The full sample reproduces the three v0.6 comparisons to the precision shown on the site. "
        "The entrant-count cutoff and confidence restriction are descriptive sensitivity checks. They select different factions and do not remove confounding.",
        "",
        "## Figurine-family comparison",
        "",
        "| Family | Factions | C or D | Entrants | Qualifiers |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, summary in sorted(results["family"].items()):
        lines.append(
            f"| {name} | {summary['teams']} | {summary['classified_c_or_d']} | {summary['entrants']} | {summary['qualified']} |"
        )
    confidence = results["snapshot_confidence"]
    worlds_confidence = results["worlds_confidence"]
    lines += [
        "",
        f"The snapshot contains {confidence['Moderate']} moderate- and {confidence['Low']} low-confidence classifications. "
        f"The Worlds subset contains {worlds_confidence['Moderate']} moderate and {worlds_confidence['Low']} low. "
        "The family group sizes are too small to separate a family effect from kit design, release timing or event selection.",
        "",
        "## Acquisition, rotation and dataslates",
        "",
        f"The snapshot has {results['availability_notes']} acquisition notes across 36 teams. Several describe a product dependency, price or unknown stock rather than a comparable availability measurement. "
        "There is no comparable acquisition series to correlate with performance. The Armageddon eligibility intervals were projected at the pre-release snapshot and cannot establish observed remaining eligibility.",
        "",
        "Dataslate stability and the proposed GT+ and Classified reference population require verified PPO responses. "
        "The import keeps the PPO faction identifiers, dataslate records, requested filters and distinct measures separate. "
        "Any comparison across periods needs a reviewed crosswalk and classification dates or explicit evidence of equivalent product and rules conditions.",
        "",
        "These faction-level results support neither causal inferences about equipment configurations nor conclusions about individual injury risk.",
        "",
    ]
    return "\n".join(lines)
