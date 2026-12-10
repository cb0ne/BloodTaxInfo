# DMCC–PPO Q3–Q4 2026 · final expanded comparison

The supplied quarterly material-change audit fills the missing nine-team
evidence screen. Its claims were reconciled with the existing DMCC
measurement and the source locators already in the archive. The handoff
itself adds no independent verification. The original methodology,
audit points and evidence labels remain in place. The
[archive-only comparison](EXPANDED_REVIEW.md) is superseded for these results.

## Timing and cohort

The 14-day ordinary cutoffs are September 9, November 11 and December 16
for the August 26, October 28 and December 2 publications. Q3 and Q4
Classified outcome buckets can include different rules environments.
The December 3–6 World Championships used Approved Ops 2025, a November
22 cutoff and event-specific rulings. These override ordinary timing
where applicable. The PPO aggregate is retained wherever the relevant
DMCC field is invariant under the selected historical attribution.
No outcomes were reassigned to an inferred event regime.
[Timing table](quarterly_timing.csv) · [Public-source register](quarterly_sources.csv)

All 26 December candidates have numeric PPO identities in Q3 and Q4.
Each historical Classified cohort has 34 ranked rows per quarter. The
additional rows are outside this fixed-panel analysis. Original
PPO entry denominators are 1,448 and 663 for GT+ in Q3/Q4, and 3,719
and 943 for All Events Classified. The script uses PPO-reported pick
rates when available and reconstructs other rates from the original
entries.

## Specified samples

The restricted panel reproduces three Q3 and four Q4 conditional joins.
The nine-team panel includes Chaos Cult, Deathwatch, Mandrakes, Nemesis
Claw, Ratlings, Raveners, Tempestus Aquilons, Vespid Stingwings, and XV26
Stealth Battlesuits in both quarters. Reviewed autumn entries identified
no new material requirement. This supports continuity inference for
those fields.

The broad panel uses 23 baseline retail, 26 baseline model, 22 added
retail, and 23 added model point pairs per quarter before the 50-game
screen. This is a wider assumption about continuity where quarter-end
coverage is incomplete. It is not verified historical equivalence.
The decision matrix holds conflicting or unresolved fields and does
not turn DMCC bounds into points. No quantified material incompatibility
was established by the supplied audit for Q3/Q4.
[Variable-level decisions](quarterly_matrix.csv) · [Original DMCC evidence labels](measurement_evidence.csv)

- The Ratlings eleven-slot clarification and the Aquilon compulsory
  sentry and specialist-cap changes predate Q3. The Vespid additional
  Warrior slot also predates Q3. The existing Vespid conditional
  baseline and coverage include the drone. No historical point was
  recalculated.
- Spectre's July standalone route changes product identity. Both
  documented routes supply the ten operatives and Beacon. The broad
  panel carries the existing one-to-two product and 11-to-14 figure
  estimates by supported inference.
- Exodites' August launch bundle supplies the fixed five models.
  The standalone preorder does not change either PPO window because
  its reported retail date is December 19. The broad analysis uses
  the one-bundle conditional point and five-figure equivalence where
  PPO reports participation. The first general Classified date
  remains uncertain.
- The July Agents-related repacks and December declassification do
  not remove the requisition exception or establish changed model
  demand. Twelve baseline and 77 coverage figures remain a conditional
  scenario. Both retail fields are withheld due to unresolved parts,
  release-route and withdrawal equivalence.
- Murderwing enters only the broad six-model baseline assumption.
  The July Raptors announcement does not resolve the shared
  Champion/Depredator body or seven-product acquisition route.
  Angels of Death contributes only its six-model baseline assumption.
  Blades of Khaine coverage remains bounded.

## Exploratory results

GT+ Classified Spearman estimates and point-pair counts:

| Specification | Q3 added packs vs raw win | Q4 added packs vs raw win | Q3 added models vs raw win | Q4 added models vs raw win |
|---|---:|---:|---:|---:|
| Restricted | −0.87 (3) | −0.63 (4) | −0.50 (3) | −0.32 (4) |
| Nine-team evidence-supported | −0.65 (9) | −0.31 (9) | −0.54 (9) | +0.14 (9) |
| Broad exploratory | −0.41 (22) | −0.18 (22) | −0.40 (23) | +0.03 (23) |

In the nine-team panel baseline retail vs raw win is +0.55/+0.27 in
Q3/Q4 and baseline models vs raw win is +0.07/−0.03. Added packs vs
placing are −0.43/−0.34 and vs pick rate +0.02/−0.12. Bayesian win
preserves the added-pack coefficients to two decimals in that panel.
For the broad sample the raw/Bayesian pack–win comparison is
−0.41/−0.35 in Q3 and −0.18/−0.15 in Q4. All Events raw pack–win
coefficients are −0.81/−0.52 in the nine-team panel and −0.30/−0.29
in the broad panel. Bayesian All Events estimates are unavailable.

Pooled GT+ pack–win rank correlation is −0.45 across 18 rows from nine
teams in the evidence-supported panel. Dropping one team across both
quarters gives −0.57 to −0.31. In the broad scenario it is −0.28
across 44 rows from 22 teams, with a leave-one-team-out range of
−0.37 to −0.19. Applying the 50-game threshold gives −0.24 across
42 broad rows. Documented DMCC points alone shift the pooled
nine-team coefficient to +0.25 across four teams and the broad
coefficient to −0.03 across 16 teams. A documented DMCC point can
still have assumed historical continuity.

The negative pack–win pattern weakens as the cohort broadens, and
it can disappear or reverse under measurement-evidence restriction.
Model–win relationships also differ by quarter. These comparisons
show where DMCC is analytically informative under the stated
assumptions. They do not establish a stable association or a causal
effect. Pooled team-quarters are repeated observations, with no
independent-row confidence intervals or causal tests.

## Reproduce

From this directory run Python 3.10+:

```sh
python expanded.py /path/to/private/2026-12-09-v1-final quarterly_matrix.csv ./rerun
```

The [screened estimates](final-results/screened.csv) retain metric-level
inclusion and source IDs. [Full Spearman results](final-results/spearman.csv)
provide raw and Bayesian outcomes, sample membership, unique counts,
game and measurement restrictions, and every leave-one-team-out result.
PPO data are attributed to Pretentious Plastic Ops and Eric Basham.
No private handoff or raw source files are included.
