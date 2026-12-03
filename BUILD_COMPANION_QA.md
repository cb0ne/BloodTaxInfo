# Build Companion QA and deployment

The Companion lives at `/build/` and uses the Hobby Hazard Atlas v1.4.2 that already ships at the site root. The Atlas navigation links to the Companion. The Companion links to the Atlas through its existing activity, hazard, tool, and evidence anchors.

The five missions and their schema are copied from the approved educational package. The chooser groups missions by their mapped Atlas activity. Prompts, safety notes, debriefs, and takeaways use the approved wording and appear as plain text. The evidence ledger and research readiness document stay in the handoff package.

## Local progress

The tab saves the active mission and stage in `sessionStorage`. Reload resumes progress in that tab. Reloading the prompt review restores the Build screen. Reflection selections stay in memory, so a restored Takeaway shows the shared copy and links. Finish and Choose another mission clear saved progress. If storage is unavailable, the workflow still works in the open document.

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

- The shipped JSON and schema match the approved files byte for byte. JSON Schema 2020-12 validation passed. The integrity check resolved all five ordered missions, 15 sources, claim IDs, and mapped steps, hazards and controls against the approved ledger and Atlas v1.4.2.
- Chromium exercised all five Prepare → Build → Reflect flows, 15 debriefs, five skip paths, five source disclosures, direct Finish, switching missions, and repeated sessions. Only M03 has transition copy, and it appears in the on-demand Build review.
- Reload, new tabs, Finish, stale IDs, unavailable storage, missing JavaScript, missing mission data, and invalid mission data were exercised. In-progress Build remained on screen during a 15-second idle background check. Request checks found only same-origin static GETs during the full mission flow. The storage check found only the active mission and stage, with zero local-storage entries or cookies.
- Keyboard checks confirmed focus transfer and visible focus. Accessibility tree checks confirmed the order of prompt, safety note, and Start build. The suite exercised touch at 320 CSS pixels, the reflow width equivalent to 400% zoom from 1280 pixels, and repeated layout checks at 200% text size. The tested screens had no axe WCAG A or AA violations.
- Chromium resolved the Atlas activity anchors and all linked Atlas hazard, tool, and evidence routes. Methods, About, worksheet, print, and browse routes also worked locally. Direct external reference hrefs matched the approved ledger. Live custom-domain access was blocked by cloud egress, so route checks used the site served locally. The checks covered Chromium and its accessibility tree. They did not include a separate screen-reader application or a physical device.

## Deployment after approval

GitHub Pages currently publishes from `main` at the repository root with `bloodtax.info` and enforced HTTPS. The site is static and has no build or dependency installation step for deployment.

After approval, merge the reviewed pull request into `main` and wait for the existing Pages publication. Check that `https://bloodtax.info/build/` loads over HTTPS, its mission file returns successfully, and the root still opens the Atlas. Walk through a mission, reload while active, finish, and open a linked Atlas activity such as `/#A01`. If rollback is needed, revert the merge on `main` and let the same Pages workflow publish the revert.
