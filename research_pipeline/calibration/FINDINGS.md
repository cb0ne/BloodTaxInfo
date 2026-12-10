# Gate 3 calibration findings

Observation date 9 December 2026. The six revision 3 packets transcribe the
normalized evidence and retain source URLs, locators and document fingerprints.
All 18 private PDFs matched the supplied byte counts and SHA-256 digests.
The six supplied packets matched the consolidated collection and passed their
original schema. The revised packets also passed Draft 2020-12 validation.
The private files and scans remain outside Git.

## Evidence completeness and bounds

`B` and `F` count acquisition units for the baseline and exhaustive permanent
inventory. `m0` and `mF` count required assembled figures. All explicit pack
bounds refer to the reported kit capacities. A conditional upper bound is a
valid assignment in the encoded model whose remaining evidence checks are
listed below. No team has a verified full US acquisition and allocation result.

| Team | Rule demand and coverage | Pack lower bound | Conditional upper or baseline witness | Full purchased / built / surplus |
|---|---|---|---|---|
| Deathwatch | 5 selected, 11 permanent. All 266 selections independently reconstructed. | F ≥ 3 standalone sets from Gravis capacity | B=1, F=3 body-group witness | 15 / 11 / 4 |
| Chaos Cult | 14 starting plus 8 mutation replacements. One fixed material configuration and all three assembly families recorded. | B=F ≥ 3 from the three constituent kit families | B=F=3. The fixed 22-model assembly is supported by the inspected booklets. US acquisition scope remains open. | 23 / 22 / 1 |
| Exodite Dragon Masters | 5 fixed figures. Mounted upgrades are informational. | Physical minimum 5 figures | No pack bound accepted for the observation scope | — / 5 / — |
| Tempestus Aquilons | 11 selected, 21 permanent. 576 selection vectors. Ten human positions and one sentry mount per pack. | F ≥ 3 permanent sets from three sentry variants | B=1, F=3 in the body and shared-part model | 33 / 21 / 12 |
| Ratlings | 11 selected, 36 permanent. Includes 20 core humanoids, one dog and 15 abhumans. | F ≥ 7, two Ratling and five abhuman packs | B=1, F=7 with the documented branches and candidate component capacities | 37 / 36 / 1 |
| Blades of Khaine | 8 selected, 35 permanent. Seven Warriors per Aspect and 14 unique Exarch builds (6/5/3). | Physical minimum 35 figures | Conventional upper bound open. Some legally valid Exarch recipes are unresolved. | — / 35 / — |

Surplus counts purchased bodies that the witness leaves unbuilt. It carries
no inference about waste or eventual use. All default structural selections
return insufficient evidence and null final tier. Missing conventional
recipes do not prove infeasibility. The solver distinguishes verified
feasibility and proven infeasibility within an evidence-complete bounded
scope. MSRP, current retailer stock and an unfinished competitive search are
outside the structural gate. No E1–E3 inclusion was adjudicated. EU means
insufficient review. There is no PPO-based loadout inference or historical
classification backfill.

## Unresolved evidence register

1. **Deathwatch.** The Tomb World booklet p. 5 shows two A sets. Steps 3–7
   match the five official body groups. The standalone product description
   corroborates the five bodies and branching counts. A standalone sprue
   key, clear frame photos or standalone booklet with part identities is
   needed to compare full part multiplicities and confirm that the two
   complete five-role builds each allocate within one standalone set. The
   conditional witness uses Sergeant/Demolisher/Gunner/Headtaker/Horde-slayer,
   then Blademaster/Aegis/Marksman/Disruptor/Bombard, then Breacher.
   [Official standalone description](https://www.warhammer-community.com/en-gb/articles/8lkeojyq/saturday-pre-order-scouts-and-stealth-suits-sneak-into-kill-team/)
2. **Chaos Cult.** The source is PDF p. 3 for operative selection and p. 5
   for the miniature replacement mechanic. The baseline includes five
   Mutants and three Torments for the full mechanic. This is an inventory
   obligation, separate from starting slots and an assertion about which
   models must be simultaneously active. Verify the dated US standalone
   product universe and any official bundle-only changes across all three
   kits.
3. **Exodite Dragon Masters.** The 9 December Approved Ops 2026 companion
   explicitly lists the team on p. 4. Verify the companion’s applicable
   event period, the official US standalone release, and whether the
   official US launch-bundle route was in scope on 9 December. A dated
   reseller preorder leads to 19 December, with no observation-day release
   confirmation. Need the launch assembly booklet’s three rider/mount
   sequences and the two Drakolithe sequences, including any exclusive
   saddle, arm or head assignments needed to complete the fixed five.
4. **Tempestus Aquilons.** Parts in steps 4c–d and 6b include the shared
   single-copy pistol and arm options. Step 8 uses the shared gunner arm
   pair. Verify the complete current standalone component counts and the
   alternative leader arms. Step 15b depicts the weapon choices. A
   third-party push-fit report leaves manufacturer support and event
   acceptance open. The one-box second-gunner workaround sits in an
   unofficial sensitivity pathway. Neither change alters the primary
   permanent reference.
5. **Ratlings.** Steps 5c, 9b and 12b illustrate selectable shield and
   weapon branches on three bodies. Validate each counted shield, paired
   arm set and weapon across actual retail sprues, plus the two Fixer
   recipes. Confirm the dated official US component-kit route. The
   seven-pack witness is conditional even with the 36-figure legal demand.
6. **Blades of Khaine.** Dire Avenger step 3b presents independent left
   and right choices. Verify exact sword, pistol and shield identities and
   fit for the four legal combinations on the applicable retail issue.
   The Banshee booklet documents mirrorswords and pistol/triskele.
   Resolve the executioner off-hand identity and the conventional
   pistol/power-weapon and triskele/power-weapon recipes. Verify the three
   Aspect product scopes. Leave combinations without documented fit open.

## Reproduction

[Schema v1.1](evidence-v1.1.schema.json) adds documented demand maxima,
unresolved recipes, release versus availability, acquisition roles,
assembly modes and optional document hashes/sizes. Candidate baseline
proofs allow the conditional Ratlings run without fabricating its full
roster enumeration. The reusable-model pathway is recorded, with numeric
results withheld pending a simultaneous-coverage model. The existing
v1.0 reader remains supported.

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python -m research_pipeline.calibration.allocate \
  research_pipeline/calibration/packets/ratlings.json --conditional
```

The [conditional solver witnesses](conditional-witnesses-v1.1.json) include
basket quantities, inventory counts and exact recipe references for four
cases. Tests independently check the 266 Deathwatch rosters, real-case
metrics and surplus, null results and the approved thresholds. Gate 3
remains open for source clearance and independent coding.
