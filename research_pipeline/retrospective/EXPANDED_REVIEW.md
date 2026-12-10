# Q3–Q4 expanded comparison · archive-only review

Superseded by the [handoff-informed final review](FINAL_REVIEW.md).

The separately referenced quarterly material-change audit was unavailable
in this workspace. This comparison uses the existing DMCC audit, the
prior linkage, the calibrated case evidence and archived PPO aggregates.
The requested nine-team evidence-supported run remains pending the audit.
The archive-only evidence-supported comparator has up to five distinct
teams. The broad panel is exploratory and could change after screening
with the supplementary audit.

The prior timing framework remains fixed. The primary lag is 14 days.
The Q3 August rules-document anchor gives September 9 and the Q4
December 2 announcement gives December 16. [Prior timeline and brackets](README.md)
PPO's World Championships exception remains relevant even under zero
lag. No outcome is split at an assumed cut. Admission assumes the
specific DMCC field is stable across the plausible regimes, rather than
using event rules as a prerequisite.

## Composition and variable-specific decisions

The restricted panel is the existing three Q3 joins and four Q4 joins.
The archive-only evidence-supported panel adds fixed model counts for
Exodites under the archived rules, for four Q3 and five Q4 model pairs.
Its retail sample remains three and four. The broad panel with available
points includes 21 Q3 and 22 Q4 teams for baseline models and 18 and 19
for retail increments. The underlying December cohort has 26 PPO
matches in both quarters. Original PPO historical Classified rows
and analysis cohorts remain distinct. Pick rates use the original PPO
denominators.

The decision table classifies historical fields independently from
the original DMCC evidence. It accepts direct documentation, supported
inference, assumption, known incompatibility, and unresolved conflict
as separate labels. None of the available cases was promoted to direct
historical equivalence for this pass.

- Aquilons use the August card with the compulsory sentry. The cited
  August Precursor change is nonmaterial. Ratlings retain their Q4
  interpretation and stay out of Q3 pending the pre-Q3 selection record.
  Vespids remain held until the pre-Q3 selection change can be dated and
  assessed against the compulsory drone and baseline figures.
- Spectre Squad enters only the broad physical model scenario. The
  available product-transition information does not settle the retail
  fields. Exodites retain the fixed five-model rules inference where PPO
  shows participation, with retail fields withheld pending the dated
  launch-bundle/standalone scope. A changed product name or SKU alone
  does not establish a change to the minimum inventory.
- Inquisitorial Agents remain held because requisition configurations
  and acquisition transitions are not dated or resolved in the available
  records. Murderwing's shared component and acquisition questions remain
  open. Angels of Death is held for historical selection/assembly
  uncertainty. Blades of Khaine contributes baseline fields where
  permitted and its coverage bounds do not become point observations.

## Main results

GT+ Classified Spearman correlations below use point pairs.

| Specification | Q3 added packs vs raw win | Q4 added packs vs raw win | Q3 added figures vs raw win | Q4 added figures vs raw win |
|---|---:|---:|---:|---:|
| Restricted | −0.87 (3) | −0.63 (4) | −0.50 (3) | −0.32 (4) |
| Evidence-supported, archive only | −0.87 (3) | −0.63 (4) | −0.74 (4) | −0.63 (5) |
| Broad, archive only | −0.35 (18) | −0.26 (19) | −0.52 (20) | −0.15 (21) |

In the broad GT+ panel, baseline packs versus raw win gave +0.39
(Q3, n=19) and +0.22 (Q4, n=20). Baseline models gave +0.13 and
+0.11 (n=21 and 22). Additional packs versus placing gave −0.28
and −0.15. Additional packs versus pick rate gave +0.28 and −0.05.
Replacing raw win with Bayesian win shrinks the extra-pack coefficients
to −0.29 and −0.21. All Events raw coefficients are −0.16 and −0.36;
All Events Bayesian data were unavailable.

Broad pooled GT+ extra packs versus raw win gives −0.29 across 37
team-quarter rows and 19 unique teams. Omitting all rows for one team
at a time yields −0.41 to −0.19. Requiring 50 games gives −0.25
(n=35), while using documented DMCC points gives −0.06 (n=30).
Broad Q3 documented-point figures versus win is −0.32, compared with
+0.01 in Q4. The estimates vary with historical attribution, outcome
definition and DMCC evidence restriction. They do not support a stable
or causal association. Pooled rows share team-level measurements across
quarters and are descriptive.

## Reproduction

Run expanded.py with the existing private PPO bundle, the archive-only
decision CSV, and an output directory. The output includes variable-level
sample composition, raw and adjusted performance, the ≥50 game screen,
a measurement-evidence restriction, and leave-one-team-out coefficients
that drop both quarters together. Undefined ranks are blank. To replace
the archive-only run, supply a complete team-quarter matrix with the
same fields and validated autumn-log membership. PPO data are attributed
to Pretentious Plastic Ops and Eric Basham.
