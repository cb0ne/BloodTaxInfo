"""Normalize the public PPO stats page responses verified in December 2026."""

from collections import Counter, defaultdict
from datetime import date
from urllib.parse import urlsplit

from .capture import digest, read_archive
from .datasets import ATTRIBUTION, PPO_RANKINGS, json_pointer, ppo_id, valid_metric

HOST = "www.pretentiousplasticops.com"
METHODOLOGY = "ppo-public-stats-2026-12-v1"

RANKING_FIELDS = {
    "composite_rank": "/rankStat/rank",
    "composite_tier": "/rankStat/tier",
    "source_tier_estimate": "/rankStat/tierEst",
    "raw_win_rate": "/winStat/value",
    "placing_rate": "/placingStat/value",
    "picks": "/sampleStat/picks",
    "team_games": "/sampleStat/games",
}

PLACING_KEYS = {"golds": "placingsGolds", "rates": "placingsRates", "intervals": "placingsIntervals"}

TABLES = (
    "ppo_dataslates", "ppo_team_ids", "ppo_event_totals", "ppo_rankings",
    "ppo_win_rates", "ppo_placing_rates", "ppo_matchup_sample", "ppo_public_provenance",
    "ppo_event_list_coverage",
)


def get_route(url):
    parts = urlsplit(url)
    prefix = "/api/stats/"
    if parts.scheme != "https" or parts.hostname != HOST or not parts.path.startswith(prefix):
        raise ValueError(f"Unexpected PPO stats URL {url}")
    return parts.path.removeprefix(prefix).rstrip("/")


def extract(row, fields):
    return {key: json_pointer(row, pointer) for key, pointer in fields.items()}


def check_metrics(values, metrics):
    for field, metric in metrics.items():
        if not valid_metric(metric, values[field]):
            raise ValueError(f"Invalid PPO {field}: {values[field]!r}")


def get_filters(params):
    year, period = params["year"], params["period"]
    if len(year) != 4 or not year.isascii() or not year.isdecimal() or period not in {"1", "2", "3", "4"}:
        raise ValueError("Expected PPO year and quarter")
    flags = {key: params[key] == "true" for key in ("isGt", "isClassified") if key in params}
    if any(params[key] not in ("true", "false") for key in flags):
        raise ValueError("Expected PPO boolean filters")
    return f"{year}-{period}", flags


def public_datasets(archives):
    tables = {key: [] for key in TABLES}
    captures = []
    team_index = defaultdict(set)
    periods = set()
    seen_urls = set()
    for archive in archives:
        manifest, payloads = read_archive(archive)
        responses = {row["id"]: row for row in manifest["responses"]}
        for request in manifest["requests"]:
            key = request["id"]
            response = responses[key]
            route = get_route(request["url"])
            if route != get_route(response["final_url"]) or request["url"] in seen_urls:
                raise ValueError(f"Unexpected redirect or duplicate PPO URL: {request['url']}")
            seen_urls.add(request["url"])
            slate, filters = get_filters(request["params"])
            periods.add(slate)
            source_id = "ppo:" + digest(
                "\n".join((request["url"], response["retrieved_at"], response["sha256"])).encode()
            )[:24]
            scope = {
                "dataslate_id": slate, **filters, "source_id": source_id,
                "retrieved_at": response["retrieved_at"],
            }
            tables["ppo_public_provenance"].append({
                **response, "id": source_id, "request_id": key, "url": request["url"],
                "params": request["params"], "rankings_url": PPO_RANKINGS,
                "attribution": ATTRIBUTION, "methodology_version": METHODOLOGY,
            })
            payload = payloads[key]
            captures.append((route, scope, request["params"], payload))
            if route == "team-lists":
                seen = set()
                for team in payload["teams"]:
                    team_id = ppo_id(team["id"])
                    if team_id in seen:
                        raise ValueError(f"Duplicate PPO team ID {team_id} in {key}")
                    seen.add(team_id)
                    team_index[slate, filters["isClassified"], team["text"]].add((team_id, source_id))
                    tables["ppo_team_ids"].append({
                        **scope, "team_id": team_id, "team_name": team["text"], "team_key": team["key"],
                    })

    for slate in sorted(periods):
        year, period = slate.split("-")
        tables["ppo_dataslates"].append({
            "dataslate_id": slate, "year": int(year), "period": int(period),
            "identifier_definition": "PPO public selector key (year-period)",
        })
    for route, scope, params, payload in captures:
        if route == "team-lists":
            continue
        if route == "event-totals":
            values = extract(payload, {
                "displayed_date_range": "/dateRange", "events": "/totalEvents",
                "player_entries": "/totalPlayers", "event_games": "/totalGames",
            })
            check_metrics(values, dict.fromkeys(("events", "player_entries", "event_games"), "matches"))
            tables["ppo_event_totals"].append({**scope, **values})
            continue
        if route == "event-lists":
            tables["ppo_event_list_coverage"].append({**scope, **event_coverage(payload["events"])})
            continue
        if route == "matchups":
            tables["ppo_matchup_sample"].extend(matchup_rows(scope, params, payload))
            continue
        names = set()
        records_key = PLACING_KEYS[params["report"]] if route == "placings" else "teams"
        for row in payload[records_key]:
            name = row["teamName"]
            if not isinstance(name, str) or not name.strip() or name in names:
                raise ValueError(f"Empty or duplicate PPO team name within response: {name!r}")
            names.add(name)
            candidates = team_index[scope["dataslate_id"], scope["isClassified"], name]
            team_id, lookup_source = next(iter(candidates)) if len(candidates) == 1 else (None, None)
            table, values = team_metrics(route, params, row)
            tables[table].append({
                **scope, "team_name": name, "team_id": team_id, "team_lookup_source_id": lookup_source,
                **values,
            })
    return tables


def team_metrics(route, params, row):
    if route == "rankings":
        values = extract(row, RANKING_FIELDS)
        check_metrics(values, {
            "composite_rank": "composite_rank", "raw_win_rate": "raw_win_rate",
            "placing_rate": "placing_rate", "picks": "entrants", "team_games": "matches",
        })
        return "ppo_rankings", values
    if route == "win-rates":
        return "ppo_win_rates", win_metrics(params, row)
    if route == "placings":
        return "ppo_placing_rates", placing_metrics(params, row)
    raise ValueError(f"Unsupported PPO stats route {route}")


def intervals(row):
    values = extract(row, {
        "lower_50": "/ci50/0", "upper_50": "/ci50/1", "lower_95": "/ci95/0", "upper_95": "/ci95/1",
    })
    check_metrics(values, dict.fromkeys(values, "raw_win_rate"))
    bounds = [values[key] for key in ("lower_95", "lower_50", "upper_50", "upper_95")]
    observed = [bound for bound in bounds if bound is not None]
    if observed != sorted(observed):
        raise ValueError("PPO credible intervals are out of order")
    return values


def win_metrics(params, row):
    values = {"team_games": row["gameStat"]["games"]}
    checks = {"team_games": "matches"}
    if params["isIntervals"] == "true":
        values.update(report="intervals", bayesian_estimate=row["winStat"]["value"], **intervals(row))
        checks["bayesian_estimate"] = "raw_win_rate"
    elif params["isIntervals"] == "false":
        counts = ("wins", "ties", "losses")
        values.update(report="rates", raw_win_rate=row["winStat"]["value"])
        values.update({key: row[key] for key in counts})
        checks.update(dict.fromkeys(counts, "matches"), raw_win_rate="raw_win_rate")
    else:
        raise ValueError("Invalid PPO isIntervals filter")
    check_metrics(values, checks)
    return values


def placing_metrics(params, row):
    report = params["report"]
    values = {"report": report, "picks": row["pickStat"]["picks"], "pick_rate": row["pickRate"]}
    checks = {"picks": "entrants", "pick_rate": "pick_rate"}
    if report == "golds":
        values.update(golds=row["placingStat"], extra_undefeats=row["extraUndefeats"])
        checks.update(golds="matches", extra_undefeats="matches")
    elif report == "rates":
        values.update(raw_placing_rate=row["placingStat"]["value"], top_placings=row["topPlacings"])
        checks["raw_placing_rate"] = "placing_rate"
        if not valid_metric("composite_score", values["top_placings"]) or (
            values["top_placings"] is not None and values["top_placings"] < 0
        ):
            raise ValueError("Invalid PPO fractional top placings")
    else:
        values.update(bayesian_estimate=row["placingStat"]["value"], **intervals(row))
        checks["bayesian_estimate"] = "placing_rate"
    check_metrics(values, checks)
    return values


def matchup_rows(scope, params, payload):
    team_id = ppo_id(params["teamId"])
    seen = set()
    for row in payload["matchups"]:
        values = extract(row, {
            "opponent_key": "/opponentKey", "opponent_name": "/opponentName",
            "matchup_rank": "/rank", "raw_win_rate": "/winStat/value",
            "games": "/games", "wins": "/wins", "ties": "/ties", "losses": "/losses",
            "opponent_share": "/share",
        })
        check_metrics(values, {
            "matchup_rank": "composite_rank", "raw_win_rate": "raw_win_rate",
            "games": "matches", "wins": "matches", "ties": "matches", "losses": "matches",
            "opponent_share": "pick_rate",
        })
        key = ppo_id(values["opponent_key"])
        if key in seen:
            raise ValueError(f"Duplicate PPO matchup opponent key {key}")
        seen.add(key)
        yield {**scope, "team_id": team_id, **values}


def event_coverage(events):
    starts = sorted(date.fromisoformat(event["startDate"]) for event in events)
    return {
        "listed_events": len(events),
        "earliest_start": starts[0].isoformat() if starts else None,
        "latest_start": starts[-1].isoformat() if starts else None,
        "events_by_source": dict(Counter(event["source"] for event in events)),
        "events_by_country_code": dict(Counter(event["countryCode"] for event in events)),
        "team_events": sum(event["isTeam"] for event in events),
        "gt_events": sum(event["isGt"] for event in events),
    }
