# Gate 3 calibration prototype

Review branch for the [Gate 2 decision](https://github.com/cb0ne/BloodTaxInfo/issues/8#issuecomment-7574744349).
The six evidence packets are starters for calibration and independent coding.
Real-team tier output is null. The directory has no production entry point
and uses no PPO results to determine what must be built.

## Run for review

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python -m research_pipeline.calibration.allocate \
  research_pipeline/calibration/packets/deathwatch.json
PYTHONDONTWRITEBYTECODE=1 python -m research_pipeline.calibration.allocate \
  research_pipeline/calibration/packets/deathwatch.json --conditional
```

Use a Draft 2020-12 validator against [evidence schema v1.0.0](evidence-v1.schema.json)
before reviewing a packet. The Python allocator uses the standard library
and performs solver-specific checks on references, counts and recipes.
Advance `packet_revision` for evidence changes and add a change-ledger record.
Advance the schema version if the contract changes.

## Evidence contract

Each packet belongs to a team, rules version, dated eligibility observation
and US retail scope. The reference is a new entrant buying official retail
packs and building permanent models, without faction-specific spares. The
source ledger stores URL, locator, dates and verification status. Source
IDs connect claims to products, variants, recipes and roster configurations.
Record availability separately from structural feasibility and use dated MSRP
in integer cents. Enter unknown availability, price and eligibility explicitly.

Each roster row enumerates physical operative variants and mandatory
auxiliaries, including maximum simultaneously required auxiliaries introduced
during play for that configuration. Enumerate distinct simultaneous variants
of a roster if their material demand changes. Keep informational choices in
the roster metadata. The adapter computes the maximum across rows for each
variant, preserving the units needed for legal duplicate selection.

Each SKU supplies counts of body and component resources per purchased pack.
A bundle is one SKU and can supply the same resource IDs as standalone packs.
A product can require minimum quantities of other SKUs in the basket. Use
consumed shared-component resources for physical dependencies that scale with
each model. Represent distinct sprue/body groups separately. An assembly
recipe consumes one body and any exclusivity-defining components. Multiple
recipes for a variant are alternatives. Per-pathway allocation is independent.
Official conventional M0 and source-documented official M1 belong in the
primary pathway. Track other recipes, operation codes and event acceptance
in a separate pathway. The current solver assumes one permanent model per
recipe and needs an extension to model interchangeable assemblies that supply
several options from a reusable body.

Structural and competitive targets are independent. The secondary inventory
takes maxima only across reviewed E1–E3 roster or variant-level records. A
variant-only claim remains a partial demand vector. The secondary full basket
also includes one legal baseline roster so that a new entrant can play. Before
marking competitive review complete, log sources, search terms, minutes and
edition. An unfinished review returns null. E4, E5 and EU stay in the ledger.
Keep PPO crosswalks as candidates until roster/rules and retail equivalence are
reviewed. An eligible team can have no picks and still needs a packet.

## Optimization and limits

The prototype enumerates integer baskets across declared SKU quantity
bounds and finds an exact feasible recipe assignment within each basket.
`B` is the minimum legal pack count. `F` minimizes full stock acquisition
subject to containing some `B`-unit legal basket. The baseline and full
inventories are separate assembly witnesses for an entrant who plans before
assembly. `m0` is the minimum built-model count among the `B`-unit baselines,
and `mF` counts the chosen full inventory. Both include compulsory auxiliary
models. Results retain the chosen witnesses, differences, unrestricted
full-inventory unit minimum, extension cost by minimum basket and a separate
least-MSRP unrestricted route when the entire scoped price set is known.

A null result signals missing evidence. A bounded infeasible result means
the declared model has no solution within its search domain. To use an
optimum beyond calibration, justify the SKU bounds, roster completeness and
all recipe constraints. Basket and roster enumeration may grow quickly.
A constraint solver or proven tighter search bounds may be needed for larger
cases. Unresolved decisions include reusable-body alternatives, conditional
retail substitution and per-unit matching across different production runs.
Record dated inputs rather than inferring these details.

## Deathwatch conditional example

The frozen project rationale reports five bodies and eleven specialist builds.
Treat it as an aggregate lead. The conditional packet tests a hypothetical
3/2/2/2/2 split, one body for each group per box, no additional shared parts
and three example selection vectors covering eleven builds. These assumptions
yield `B=1`, `F=3`, `m0=5` and `mF=11`. A hypothetical 4/2/2/2/1 split
with the same aggregate would require four packs under the same simple
one-body-per-group assumptions. The group bottleneck can dominate the
total-body lower bound, and shared components could change it further.

The official group memberships, current errata and US acquisition scope are
pending. The Cloud request to the official article was denied and the access
change did not take effect. Before replacing the assumptions, transcribe the
official instruction groups and alternative builds with step locators, verify
the applicable rules and update, and record US products and per-pack sprues.
Default execution returns insufficient evidence and a null tier.
[Official build-design lead](https://www.warhammer-community.com/en-gb/articles/ernhblyw/the-new-deathwatch-kill-team-is-packed-with-specialists-and-shoulder-pads/)
