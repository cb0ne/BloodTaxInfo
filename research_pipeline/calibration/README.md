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

Use a Draft 2020-12 validator against [evidence schema v1.1.0](evidence-v1.1.schema.json)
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

## Calibration results

See the [findings, completeness matrix and unresolved evidence register](FINDINGS.md).
The [conditional witnesses](conditional-witnesses-v1.1.json) record the
allocation of documented variants. Use the default command to see the
evidence gate and `--conditional` to reproduce a conditional result.

## Gate 3C proposal

The CLI defaults to the proposed distinct material coverage measure.
Use `--measure exhaustive` to reproduce the earlier sensitivity results.
The Python `assess` API retains its exhaustive default for existing callers.
See the [seven-case Gate 3C comparison](gate3c/REVIEW.md) for definitions,
conditional results and outstanding evidence.
