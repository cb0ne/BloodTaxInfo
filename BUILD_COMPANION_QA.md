# Build Companion QA and deployment

The Companion lives at `/build/` and uses the Hobby Hazard Atlas v1.4.2 that already ships at the site root. The Atlas navigation links to the Companion. The Companion links to the Atlas through its existing activity, hazard, tool, and evidence anchors.

The five existing missions keep the approved wording, sources, and Atlas mappings. The debrief separates the selected observation, shared takeaway, mapped hazards, and applicable Atlas controls. Control labels come from the Atlas. The mission data selects the labels relevant to the educational scope, so the manual plastic cleanup mission leaves the shared residue and airborne exposure controls to the Atlas.

## Update the mission catalog

Add missions to `build/missions.json` using a distinct, stable mission ID. Use an existing activity label or add one for the matching Atlas activity ID. The chooser shows only activities with missions and preserves the order in which activities and missions first appear in the catalog. Add any newly referenced sources, exact Atlas hazard and control labels, and approved claim IDs to the respective data files. Choose debrief controls from the mission's existing Atlas mapping. Run the schema and integration checks after each catalog change. The evidence ledger and research readiness document stay in the handoff package.

## Local progress

The tab saves the active mission, stage, and optional response ID in `sessionStorage`. Reload restores a selected debrief when its response still exists. Takeaway displays its shared content when reflection was skipped, an earlier saved session lacks a response ID, or the response has since been removed. Reloading the prompt review restores Build. Finish and Choose another mission clear the saved record. The flow still works in the open document when storage is unavailable.

## Reproduce the checks

From the repository root, start the static site.

```sh
python3 -m http.server 3000 --bind 127.0.0.1
```

In another shell, run the following checks. Install the test dependencies into a local Python environment and a temporary Node directory if they are absent. Chromium must be installed for the command shown. With Playwright-managed Chromium, omit `CHROMIUM_PATH`.

```sh
python3 -m pip install jsonschema==4.26.0
npm install --prefix /tmp/bloodtax-qa playwright@1.62.1 axe-core@4.11.1

node --check build/companion.js
python3 tests/validate_companion.py
NODE_PATH=/tmp/bloodtax-qa/node_modules CHROMIUM_PATH=/usr/bin/chromium \
  node --test tests/companion.browser.cjs
```

Run the validator with `--ledger /path/to/EVIDENCE_LEDGER.md` to compare claim IDs and direct reference URLs with the approved evidence ledger. Set `ATLAS_URL` with a trailing slash to test the static site at a different local address.

## Verification

- All approved fields in the five original mission records remain identical to the educational package. JSON Schema 2020-12 and integration validation passed for the five missions, 15 sources, claim IDs, and Atlas v1.4.2 mappings. The added catalog test validated and rendered a sixth mission in a new activity, then confirmed both validators reject duplicate mission IDs.
- All eight Chromium tests passed. The suite exercised all five Prepare → Build → Reflect flows, 15 debriefs, five skip paths, five source disclosures, direct Finish, switching missions, and repeated sessions. Only M03 has transition copy, and it appears in the on-demand Build review.
- Reload restored the selected debrief and the changed response. Tests also covered skipping after a selection, legacy and stale responses, corrupt state, new tabs, Finish, unavailable storage, and missing or invalid assets. In-progress Build remained on screen during a 15-second idle background check. Request checks found only same-origin static GETs during the full mission flow. The storage check found only the active mission, stage, and optional response ID, with zero local-storage entries or cookies.
- Keyboard checks confirmed focus transfer and visible focus. Accessibility tree checks confirmed the order of prompt, safety note, and Start build. The suite exercised touch at 320 CSS pixels, the reflow width equivalent to 400% zoom from 1280 pixels, and repeated layout checks at 200% text size. The tested screens had no axe WCAG A or AA violations.
- Chromium resolved the Atlas activity anchors and all linked Atlas hazard, tool, and evidence routes. Methods, About, worksheet, print, and browse routes also worked locally. Direct external reference hrefs matched the approved ledger. GitHub Pages reports the current production revision as built. Cloud egress blocked HTTPS requests to the public domain, so Companion and Atlas route checks ran locally against the branch. The checks covered Chromium and its accessibility tree. They did not include a separate screen-reader application or a physical device.

## Deployment after approval

GitHub Pages currently publishes from `main` at the repository root with `bloodtax.info` and enforced HTTPS. The site is static and has no build or dependency installation step for deployment.

After approval, merge the reviewed pull request into `main` and wait for the existing Pages publication. Check that `https://bloodtax.info/build/` loads over HTTPS, its mission file returns successfully, and the root still opens the Atlas. Walk through a mission, reload while active, finish, and open a linked Atlas activity such as `/#A01`. If rollback is needed, revert the merge on `main` and let the same Pages workflow publish the revert.
