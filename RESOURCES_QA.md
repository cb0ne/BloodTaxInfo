# Modelling resources review and QA

## Routes

| Route | Purpose |
|---|---|
| `/` | Existing Hobby Hazard Atlas, with two resource links below its introduction |
| `/tools/modelling-burden/` | General project cost and time estimates, in-page scenario comparison, copyable totals and links to Atlas guidance |
| `/research/cost-of-keeping-up/` | Independent, preliminary Kill Team research, frozen on 8 December 2026 |
| `/build/` | Existing Build Companion. Atlas bench checks continue to deep-link into it. |

The calculator uses the supplied estimator's input groups and formulas. It starts blank. The illustrative scenario uses the handoff fixture. Blank cost and time fields contribute zero to totals, and blank delegated and group hours display as unknown. Differences between A and B require a common positive horizon and confirmation of comparable build coverage. Comparison and inputs are held in page memory and clear on reload. Research scenario links pass only a team name and a projected eligibility context. The intended months field, costs and hours remain blank.

Atlas guidance uses activities A01–A06. Positive baseline assembly and painting hours show their corresponding task guides. The checklist covers specific materials and techniques, including resin, adhesives and spraying. Drilling has no dedicated Atlas topic and is marked as a coverage gap.

## Research provenance

`research/cost-of-keeping-up/snapshot-v0.6.json` is the single public data file. It has stable team IDs and separate records for structural classifications, Worlds results, Q3 overall assessment and Armageddon projections. The source ledger, confidence, rationales, historical dates and unresolved observations are retained. The supplied standalone files and internal memo remain outside the repository.

The imported 36 team classifications, 33 Worlds records and Q3 assessments, acquisition notes and source lists matched the supplied v0.6 reference. The published counts reconcile to 296 Worlds entrants and 32 qualifiers. Build tiers S/A/B/C/D contain 7/5/8/10/6 teams. The three reported 33-team rank correlations reproduce to the published precision. The earlier 14-team figures are carried forward as labelled in the original preview. The import preserves the source's observations and projections with their dates. It does not independently verify original reporting, retailer stock, announced eligibility, or the older 14-team figures. The 43 distinct external HTTPS destinations were checked against the input, not for live availability.

Preserve this snapshot when revising the study. Recheck affected classifications when kit contents or applicable rules change. Results and availability can be captured in a new dated snapshot. The site uses no external scripts, live scraping, or scheduled updates.

## Checks

From the repository root, start a static server with `python3 -m http.server 3000`. Use Playwright and axe-core from the existing QA setup. There is no production build or configured lint command.

```sh
node --check tools/modelling-burden/calculator.js
node --check research/cost-of-keeping-up/research.js
python3 tests/validate_companion.py
NODE_PATH=/tmp/bloodtax-qa/node_modules CHROMIUM_PATH=/usr/bin/chromium \
  node --test tests/companion.browser.cjs tests/resources.browser.cjs
```

The deterministic calculator fixture produces $170 upfront, 18 initial hours, $230 total and 30 personal hours over 12 months, with $19.17 and 2.5 hours per month. Delegated 6 hours and group 9 hours remain separate. Browser tests exercise copy, clearing, invalid values, equivalent and incompatible comparisons, no input requests or browser storage, all Atlas topic routes, research views and CSV downloads, and mobile focus and reflow with axe checks. Existing Companion tests and the test schema were aligned with the already-shipped 1.3.0 catalog. Production Companion code and data are unchanged.

The custom domain was unreachable from the cloud environment, so browser checks used the branch served locally. A physical device and separate screen reader were outside this check.

## Publication after approval

The site is served directly from the root of `main` by the current GitHub Pages configuration. After an approved merge, verify both resource links and routes on the custom domain, inspect the calculator results and a research profile, then open an Atlas task and its bench check.
