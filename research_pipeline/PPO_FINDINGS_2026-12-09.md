# Preliminary PPO findings

*The Cost of Keeping Up* · Draft for review

Data from Pretentious Plastic Ops, developed by Eric Basham. Capture window 2026-12-09T19:07:01+00:00 to 2026-12-09T19:11:10+00:00 UTC. Methodology `ppo-public-stats-2026-12-v1`. [PPO rankings](https://www.pretentiousplasticops.com/stats/rankings)

## Coverage and sample sizes

The primary cohort uses PPO's GT+ Events and Classified switches. GT+ requires at least 16 players and four rounds. The broader All Events selection requires at least eight players and three rounds. Coverage is reported in PPO's slate buckets.

| Slate | PPO date label | Events | Player entries | Event games | Ranked team rows |
|---|---|---:|---:|---:|---:|
| 2024-1 | Dec 15 - Mar 27 | 62 | 1614 | 3327 | 28 |
| 2024-2 | Mar 28 - Jun 27 | 55 | 1404 | 2828 | 32 |
| 2024-3 | Jun 28 - Oct 08 | 44 | 1395 | 3245 | 32 |
| 2024-4 | Oct 05 - Jan 29 | 51 | 1582 | 3786 | 36 |
| 2025-1 | Jan 30 - Apr 30 | 68 | 1975 | 4344 | 38 |
| 2025-2 | May 01 - Jul 28 | 71 | 1924 | 4369 | 40 |
| 2025-3 | Jul 23 - Oct 27 | 55 | 1760 | 4227 | 42 |
| 2025-4 | Oct 24 - Feb 02 | 48 | 1297 | 2800 | 30 |
| 2026-1 | Jan 28 - Apr 27 | 75 | 2129 | 4833 | 34 |
| 2026-2 | Apr 30 - Aug 26 | 93 | 2686 | 6722 | 34 |
| 2026-3 | Aug 27 - Nov 21 | 48 | 1448 | 3566 | 34 |
| 2026-4 | Nov 05 - Dec 07 | 12 | 663 | 2334 | 34 |

The 2024-1 All Events list returned 232 events with starts from 2023-12-15 through 2024-03-24. The date labels above can span a different range.

The 2026-4 All Events list returned 35 events with starts from 2026-11-14 through 2026-12-06. The date labels above can span a different range.

Player entries can count the same person at multiple events. Team games use PPO's team-level denominator and can count opposite sides of one game across team rows.

## Population and sample-size sensitivity

Win rates below are unweighted medians across teams with observed rates. Pick counts are summed across ranked rows. The 50-game threshold is a descriptive sensitivity check.

| Slate | Events filter | Teams filter | Events | Teams | Ranked picks | Median raw win | Teams with 50+ games | Median raw win with 50+ games |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2026-3 | All | All | 247 | 49 | 3949 | 50.0% | 41 | 50.5% |
| 2026-3 | All | Classified | 247 | 34 | 3719 | 50.7% | 34 | 50.7% |
| 2026-3 | GT+ | All | 48 | 47 | 1499 | 50.0% | 35 | 51.2% |
| 2026-3 | GT+ | Classified | 48 | 34 | 1448 | 51.2% | 34 | 51.2% |
| 2026-4 | All | All | 35 | 44 | 970 | 49.1% | 30 | 49.9% |
| 2026-4 | All | Classified | 35 | 34 | 943 | 49.8% | 30 | 49.8% |
| 2026-4 | GT+ | All | 12 | 36 | 665 | 49.8% | 28 | 50.2% |
| 2026-4 | GT+ | Classified | 12 | 34 | 663 | 49.8% | 28 | 50.0% |

| Slate | All Events and All Teams rank 1 | GT+ Classified rank 1 (games / picks) | Highest GT+ Classified pick rate |
|---|---|---|---|
| 2026-3 | Phobos | Insidiants (460 / 95) | Angels of Death (8.0%) |
| 2026-4 | Nemesis Claw | Exaction (84 / 11) | Nemesis Claw, Insidiants (6.8%) |

## Raw performance, adjustment and uncertainty

Absolute shifts are calculated across team rows with both a raw rate and a Bayesian mean at the same slate and filter settings. Widths describe PPO's 95% credible intervals.

| Slate | Outcome | Paired rows | Median absolute shift | Median 95% interval width |
|---|---|---:|---:|---:|
| 2026-3 | Win | 34 | 1.1 pp | 12.7 pp |
| 2026-4 | Win | 34 | 1.2 pp | 14.1 pp |
| 2026-3 | Placing | 34 | 2.6 pp | 13.3 pp |
| 2026-4 | Placing | 34 | 4.1 pp | 15.2 pp |

## Missingness

Missing cells across 414 primary ranking rows:

- `team_id` missing for 0 rows.
- `composite_rank` missing for 0 rows.
- `raw_win_rate` missing for 0 rows.
- `placing_rate` missing for 0 rows.
- `picks` missing for 0 rows.
- `team_games` missing for 0 rows.
- Classified selector IDs with no linked primary ranking row by slate: 2024-1 (6), 2024-2 (2), 2024-3 (2).
- Win estimates with a complete Bayesian mean and 95% interval: 68/68 captured interval rows. Interval requests cover Q3 and Q4 2026.
- Placing estimates with a complete Bayesian mean and 95% interval: 68/68 captured interval rows. Interval requests cover Q3 and Q4 2026.
- The matchup sample has 31 opponent rows for one selected team. It covers a single slate and filter combination.

## Interpretation

PPO composite rank uses a conservative combination of win and placing performance. The separate win and placing tables preserve raw rates, Bayesian means and credible bounds. Pick rate measures representation. Raw win rates count ties as half wins and exclude mirrors. PPO's placing definition awards fractional top placements at a rate of one slot per eight eligible entries.

The Q4 2026 bucket includes events using WCW rules before the official slate release. The Q1 2026 selector distinguishes pre- and post-emergency-change versions of Murderwing and Plague Marines. Aggregates cannot establish how every event was assigned, Classified eligibility was applied, or how well events cover regions and formats.

No team-period pair in this pass has a reviewed crosswalk and evidence of both rules and product equivalence for carrying a modelling-burden tier into an earlier slate. The historical burden comparison therefore has zero eligible pairs. Worlds results and the Q3 community assessment remain separate sources. The PPO sample describes competitive outcomes within these filters and does not establish a causal effect of modelling burden.
