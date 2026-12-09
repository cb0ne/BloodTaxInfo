# PPO public API discovery

Verified 9 December 2026. The rankings page returned HTTP 200. Its public client calls same-origin JSON endpoints on `www.pretentiousplasticops.com`, and the sampled endpoints returned JSON over HTTPS without authentication. The underlying service behind those routes is unobserved. [Pretentious Plastic Ops rankings](https://www.pretentiousplasticops.com/stats/rankings)

## Endpoints and filters

All routes below are GETs under `https://www.pretentiousplasticops.com/api/stats`.
Common query parameters are `year` (four digits), `period` (`1`–`4`),
`isGt` and `isClassified` (lowercase `true` or `false`).
The page requests one aggregate per selection without pagination parameters.
The verified public responses contain arrays or a single totals object.

| Route | Parameters | Observed data |
|---|---|---|
| `/rankings/` | All common parameters | `teams[]`: display name, composite rank and tier, source `tierEst`, raw win and placing rates, games and picks |
| `/event-totals/` | All common parameters | `dateRange`, `totalEvents`, `totalPlayers`, `totalGames` |
| `/team-lists/` | `year`, `period`, `isClassified` | `teams[]`: numeric `id`, symbolic `key`, display `text` |
| `/win-rates/` | All common parameters plus `isIntervals` | `false`: raw win rate and W/T/L counts. `true`: Bayesian win rate and 50% and 95% credible intervals. Both have a game count |
| `/placings/` | All common parameters plus `report=golds\|rates\|intervals` | Golds and extra undefeated finishes, raw placing rate and fractional top placings, or Bayesian placing rate and 50% and 95% credible intervals, respectively. All include picks and pick rate |
| `/matchups` | All common parameters plus numeric `teamId` | `matchups[]`: opponent key and name, matchup rank, win rate, games, W/T/L and opponent share |
| `/event-lists/` | `year`, `period`, `isGt` | `events[]`: name, start date, country code, players, rounds, source, GT and team-event flags |

The rankings page uses `/rankings/` for the table and `/event-totals/` for
its selector summary. Sibling stats pages expose the other routes above.
For example, [GT+ Classified ranking for Q4 2026](https://www.pretentiousplasticops.com/api/stats/rankings/?year=2026&period=4&isGt=true&isClassified=true).

Both filters work independently. In Q4 2026, switching from All Events to
GT+ reduced the event total from 35 to 12. Within GT+, switching from All
Teams to Classified reduced ranked team rows from 36 to 34 and reported
player entries from 665 to 663. PPO defines GT+ as at least 16 players
and four rounds and the All Events selection as at least eight players and
three rounds. The sampled aggregates do not document how historical
Classified eligibility is assigned or how exceptions are handled.
[Events UI](https://www.pretentiousplasticops.com/stats/events)

## IDs and coverage

The public selector IDs are `2024-1` through `2026-4`, one for each quarter
of those three years. They are sent as separate `year` and `period`
values. The selector labels `2024-4` “New Edition!”. There is no separate
internal dataslate ID in the sampled JSON. The earliest event start in the
verified `2024-1` All Events list is 15 December 2023. The quarter keys
represent PPO's slate buckets. Displayed date ranges overlap across some
buckets and lack explicit years. The Q4 2026 selector says the bucket
includes events using WCW rules before the official slate release.
[Rankings selector](https://www.pretentiousplasticops.com/stats/rankings)

The [observed team ID index](PPO_TEAM_IDS.md) gives PPO's numeric IDs and
keys. The team-list route has no GT+ parameter. The adapter links an exact
display name only when the same slate and Classified setting have one
unambiguous selector ID for that name. It records the lookup response
alongside the observation. A missing or ambiguous match leaves the team ID
empty. PPO gave different IDs to the versions of Murderwing and Plague
Marines around the 1 April 2026 emergency updates. These IDs describe PPO
teams and versions. A separate reviewed crosswalk is required for the
project's modelling classifications.
[Matchup selector](https://www.pretentiousplasticops.com/stats/matchups)

## Metric semantics and study selection

PPO displays rates on a 0–1 scale in JSON. Its raw win rate counts ties as
half wins and excludes mirrors. Placing uses one top placement per eight
legitimate players, with fractional awards. The site describes the composite
rank as a conservative combination of win and placing estimates. The pipeline
preserves `tierEst` under its source-derived label because its exact formula,
unit and relation to the composite score remain unverified. The pipeline
retains the source's Bayesian means and central bounds directly.
[Rankings](https://www.pretentiousplasticops.com/stats/rankings) · [Win rates](https://www.pretentiousplasticops.com/stats/win-rates) · [Placings](https://www.pretentiousplasticops.com/stats/placings)

The private 9 December 2026 study captured 62 distinct JSON requests. It
used rankings, totals and Classified team lists for all 12 GT+ Classified
slates. For Q3 and Q4 2026 it also sampled all three alternative rankings
and totals filter combinations, the All Teams lists, both win-rate reports
and all three placing reports under GT+ Classified. Discovery additionally
sampled `teamId=1` for Q4 2026 GT+ Classified and the All Events lists for
`2024-1` and `2026-4`. Matchup results are a single-team schema and coverage
check. The event lists were sampled at the coverage endpoints.

The preliminary report uses descriptive, unweighted team summaries within
each slate and filter cohort. Early-slate adjustment and interval coverage,
geographic completeness, and event-by-event assignment rules remain open.
