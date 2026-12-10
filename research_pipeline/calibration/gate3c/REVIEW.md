# Gate 3C · Distinct Material Configuration Coverage

Proposed primary measure for researcher review. The existing exhaustive
measure is available as a sensitivity analysis and for comparison with the
earlier protocol. The observation scope is an entrant buying official
products under the standalone-first rule, assembling permanently and
representing material variants as documented.

## What counts

Cover one physical instance of each documented, legally selectable material
configuration and retain at least one complete legal inventory. A build
representing one variant cannot count as a different variant. Weapon or
loadout choices that change the physical configuration are distinct.
Informational choices and cosmetic variants add zero demand. Duplicates
required for a legal inventory remain required, including compulsory
auxiliary and replacement models already included in the baseline. Extra
copies needed only to field another legal selection are part of exhaustive
sensitivity.

For each legal roster, the candidate distinct inventory takes the
componentwise maximum of that roster's counts and one of each material
configuration. The allocator checks shared bodies and components in the
approved product universe. It returns four independent minima with
witnesses and two differences.

| Quantity | Definition |
|---|---|
| B | Fewest retail units supporting a legal inventory |
| F | Fewest retail units supporting a distinct-coverage inventory |
| m0 | Fewest built figures in a feasible legal inventory |
| mF | Fewest built figures in a feasible distinct-coverage inventory |
| Incremental requirements | F − B retail units and mF − m0 built figures |

Retail and model optima can use different witnesses. The retail difference
compares minima for inventories planned before assembly. Earlier exhaustive
F retains its minimum-baseline-basket nesting requirement. The structural
comparison uses the same official product universe in both cases. The
exhaustive nested and nonnested outputs remain available to diagnose any
difference attributable to basket nesting in future cases.

## Seven-case comparison

Pack counts and built-model counts are paired as baseline → coverage.
The computed examples remain conditional. Rules-only counts in the last
two rows are not feasibility results.

| Team | Distinct packs | Distinct figures | Distinct increments packs / figures | Exhaustive packs | Exhaustive figures |
|---|---:|---:|---:|---:|---:|
| Deathwatch | 1 → 3 | 5 → 11 | 2 / 6 | 1 → 3 | 5 → 11 |
| Chaos Cult | 3 → 3 | 22 → 22 | 0 / 0 | 3 → 3 | 22 → 22 |
| Tempestus Aquilons | 1 → 3 | 11 → 15 | 2 / 4 | 1 → 3 | 11 → 21 |
| Ratlings | 1 → 4 | 11 → 17 | 3 / 6 | 1 → 7 | 11 → 36 |
| Vespid Stingwings | 1 → 1 | 11 → 11 | 0 / 0 | 1 → 2 | 11 → 15 |
| Exodite Dragon Masters | null | null (rules inventory 5 → 5) | null | null | null (rules demand 5) |
| Blades of Khaine | null | null (rules-only 8 → 21 under legal Aspect mixing) | null | null | null (rules demand 35) |

- **Deathwatch.** Eleven single-copy variants already drive exhaustive
  coverage. Three packs are still needed for the three Gravis builds.
  Standalone equivalence remains open.
- **Chaos Cult.** The legal baseline already includes the 14 starting
  figures and eight replacement models. Dated US acquisition scope is open.
- **Aquilons.** Keeping one of each of the three sentry weapons permanently
  assembled still takes three mounts. Choosing a legal specialist roster
  reduces the extra Trooper copies. The official shared-part completeness
  question remains open.
- **Ratlings.** The core-only legal witness already fits inside the
  17-configuration floor. Two Ratling packs supply the shared Fixer body
  and two abhuman packs can supply the five distinct abhuman builds.
  Multiplicities, weapon and shield fit, and US component SKU scope remain
  conditional.
- **Vespids.** The targeted packet uses the legacy one-box lead and an
  explicit hypothesis about one leader, four specialists, repeatable
  Warriors and the drone. Verify the current selection card, any operative
  and kit alternatives, the drone requirement and standalone sprues before
  treating the contrast as source-confirmed.
- **Exodites and Blades.** Five fixed Exodite figures yield no rules-only
  increment. Blades' distinct floor includes 14 Exarchs and seven Warrior
  figures across the three Aspects. The current assembly and effective-date
  gaps stay open, including the conventional fit of all Exarch choices.

Competitive targets are contextual and evaluated when there is eligible
E1–E3 evidence. A partial target result describes only the documented
subset. This pass has no adjudicated targets for these seven cases.
The absence of a target estimate does not imply competitive irrelevance.

## Alternative practices

The Aquilon evidence records a reported alternate-arm second gunner and a
reported push-fit sentry. Ratling shared shield and weapon choices are
conventional assembly constraints. Proxying, magnetising, kitbashing and
other unofficial material substitutions are contextual observations only.
No adjustment for those practices was applied to the primary measurement.
The coverage code does not evaluate representation interchangeability,
event policies or reusable-body designs.

## Reproduce and review

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python -m research_pipeline.calibration.allocate \
  research_pipeline/calibration/packets/ratlings.json --conditional
PYTHONDONTWRITEBYTECODE=1 python -m research_pipeline.calibration.allocate \
  research_pipeline/calibration/packets/ratlings.json --conditional --measure exhaustive
```

The six original evidence packets are unchanged. The seventh conforms to
the existing schema. Numeric outputs follow existing evidence gates and
remain null by default for these cases. No Gate 3C tiers are proposed.
Before a full-field audit, review the strict material identity rule,
independent optima and the treatment of compulsory replacement models.
The current solver can use a conditional baseline certificate when its
legal witness already fits within the distinct floor. Other incomplete
roster spaces still need enumeration or a proof before an exact minimum
can be reported.
