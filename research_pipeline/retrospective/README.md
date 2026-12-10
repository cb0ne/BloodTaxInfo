# DMCC–PPO retrospective linkage

This review keeps the December 9 DMCC v1.0.0 audit fixed and carries
only reviewed point scenarios through materially compatible windows.
It preserves the assumptions already attached to those points.
The four carried teams remain conditional on the same product and
assembly assumptions used in DMCC. No historical estimate was
recalculated because the archived evidence did not support a replacement
for an affected field.

## Release timeline and timing rules

The official Kill Team downloads index was blocked by Cloud egress.
The timeline therefore distinguishes a dated official announcement,
archived publisher-index dates for individual team rules, explicit PPO
exceptions, and unknown dates. The latter are left blank. A PPO window
label is an outcome bucket and cannot establish an official publication
date. The 2024 Q4 edition boundary is used to screen older rows.

| Anchor | Publication or archived document date | 14-day date | Evidentiary basis |
|---|---|---|---|
| Edition boundary, PPO 2024 Q4 | — | — | PPO marks New Edition |
| 2025 Q1–Q4, 2026 Q1 general | — | — | Announcement dates unverified |
| 2026 Q1 emergency | 2026-04-01 | PPO split | Separate Murderwing and Plague Marines IDs |
| 2026 Q2 | 2026-04-29 | 2026-05-13 | Blades team-rules anchor |
| 2026 Q3 | 2026-08-26 | 2026-09-09 | Aquilons team-rules anchor |
| 2026 Q4 | 2026-12-02 | 2026-12-16 | Archived official balance announcement |
| December eligibility companion | 2026-12-09 | — | Publication of the December candidate list |

The Q3 aggregate spans August 27–November 21. It straddles the August
document anchor at 7, 14 and 21 days, while zero lag places the anchor
before the window. The Q4 aggregate displays November 5–December 7.
The separate archived event listing places starts November 14–December 6.
The December announcement falls inside the Q4 window at zero lag and
outside it at 7, 14 and 21 days. PPO explicitly includes pre-release WCW
rules, so the date convention does not override that exception. The
archived aggregate has no outcomes keyed to either side of a cut. No
outcome counts were reassigned. The carried cases use the same conditional
DMCC points across the plausible regimes, so the four lags give the same
included rows and coefficients. This is a temporal attribution assumption
and does not verify event adoption.

[Official downloads index](https://www.warhammer-community.com/en-gb/downloads/kill-team/)
· [December balance announcement](https://www.warhammer-community.com/en-gb/articles/nvmk1oyg/the-kill-team-rules-update-december-2026/)
· [PPO archive and version IDs](https://github.com/cb0ne/BloodTaxInfo/blob/4fce951/research_pipeline/PPO_API.md)

## Carry decisions and populations

| Team | Q3 | Q4 | Basis and open issue |
|---|---|---|---|
| Chaos Cult | Conditional carry | Conditional carry | Latest ploy and damage changes and prior mutation timing do not change the modeled replacements. Same three kit families, with dated US scope still conditional. |
| Deathwatch | Conditional carry | Conditional carry | Archived update log and October/December cards support unchanged selection. Same standalone route was already released, with exact standalone sprue equivalence still open. |
| Tempestus Aquilons | Conditional carry | Conditional carry | August release-card selection and Precursor update support continuity through Q3/Q4. Do not extend earlier without locating the prior material sentry selection change. |
| Ratlings | Hold | Conditional carry | November update changes Shoot and Hide. A dated earlier selection interpretation is needed for Q3. Shared abhuman and US scope conditions remain. |

The 26 December candidates are a fixed comparison frame. PPO's historical
Classified selector includes different teams. Q4 has 34 archived rows
per cohort. All 26 December candidates appear, plus eight earlier-list
teams. The latter are Exaction, Farstalkers, Fellgor, Hand of the Archon,
Kasrkin, Hierotek, Breachers and Salvagers. The archived earlier companion
omits Exodites, so the December listing cannot date their effective
eligibility in Q4. Q3 also has 34 per cohort. The screen preserves actual
PPO identities and presence for each slate, including Q1 split versions,
without assigning December values to them or creating zero-pick rows
from absences. All pre-Q3 rows remain on hold. Published pick rates use
each cohort's original PPO entry denominator, never the carried subset.

[Earlier companion](https://assets.warhammer-community.com/eng_06-05_kt_approved_ops_2025_tournament_companion-9yxtdulpgd-ktlq8bvdto.pdf)
· [December companion](https://assets.warhammer-community.com/eng_09-12_kill_team_approved_ops_2026_key_downloads_tournament_companion-vhztk7wb6x-msxmxtfjb5.pdf)
· [Calibration evidence](https://github.com/cb0ne/BloodTaxInfo/blob/66b8d5b/research_pipeline/calibration/FINDINGS.md)

## Exploratory results

Spearman correlations use midranks and available point pairs. There are
zero independently source-cleared DMCC points in the carried group.
Conditional bounds were excluded from numeric comparisons. Bayesian
win and placing rates are included where archived, for GT+ only.

| GT+ Classified subset | Team-slate rows | Unique teams | Extra packs vs raw win | Extra figures vs raw placing | Extra packs vs pick rate |
|---|---:|---:|---:|---:|---:|
| Q3, also ≥50 games | 3 | 3 | −0.87 | −0.50 | +0.87 |
| Q4 | 4 | 4 | −0.63 | −0.11 | −0.63 |
| Q4, ≥50 games | 3 | 3 | −0.87 | −1.00 | 0.00 |
| Pooled Q3/Q4 | 7 | 4 | −0.70 | −0.30 | −0.06 |
| Pooled, ≥50 games | 6 | 3 | −0.83 | −0.60 | +0.62 |

All Events Q4 changes the extra-figures/placing coefficient to +0.78.
The GT+ pooled pack/win coefficient ranges from −0.95 to 0.00 when
one team and all its rows are omitted. Pooled pick-rate sensitivity
changes sign. Pooled estimates are descriptions of repeated team-slates,
weighted by presence in the archive. They do not supply independent
replication, uncertainty intervals or causal estimates. Different rules
and opponents can change gameplay outcomes even if material inventory is
stable. The small carried subset is not representative of the population.

Minimum additional evidence is the official historical publication dates
still blank, a dated change/no-change comparison for held team-periods,
and source evidence for the outstanding product conditions. Only request
outcome splits where materially different regimes remain in one aggregate
and the split would change the eligible sample. An event-level rules
crosswalk is unnecessary for an invariant material inventory.

## Reproduce

Run Python 3.10 or newer with the existing normalized PPO analytical
bundle. The bundle, raw archives and source correspondence remain
private. The committed reference contains selected audit-derived fields
and public source links, while results retain only derived joins and
population screens. Attribution: Pretentious Plastic Ops and Eric Basham.

```sh
python research_pipeline/retrospective/analyse.py /path/to/private/2026-12-09-v1-final ./results
```
