# The Cost of Keeping Up · Explorer prototype

Open the generated `index.html` directly in a modern browser. The file contains the interface and dataset and runs offline. Evidence links lead to the original online sources. The prototype lives under `research/dmcc-explorer/` on its own branch.

## Tier-led design review

The default view is an S–D board with original typographic team emblems, alphabetical order within each tier, and a dagger for the three conditional D placements. The board reads the original audit’s 23 provisional point classifications and three conditional D bounds directly. Team profiles give the named acquisition routes and their qualifications.

Getting in shows the baseline ranges separately. The competitive section summarises the published PPO retrospective with attribution, its evidence sensitivity and source links. Research methods and data contains the quantitative comparison as a collapsed advanced view. The linked baseline shortcut expands it. The existing evidence, search and sort controls are retained.

Team profiles show both units, product and assembly notes where the pinned research contains supporting narrative, and eligibility context linked to the companion. Bounds and unresolved values use text. Native dialogs and controls support keyboard navigation and restore focus on close.

Desktop and mobile review images are in `review/` under the `tier-` filenames.

## Dataset and future extension

Run `python3 research/dmcc-explorer/build.py` from the repository root to rebuild the portable HTML from the committed JSON. Pass `--audit /path/to/dmcc_audit_v1.0.0.csv` to regenerate the JSON from the original audit. Add `--check` to verify the generated files. The dataset records the source CSV checksum and row count. It retains all original fields for the 26 companion-listed candidates. The pinned retrospective reference supplies the stable PPO identifiers.

The UI reads the original point and bound fields directly. Angels of Death, Blades of Khaine and Inquisitorial Agents have conditional retail floors of five, twelve and eleven additional products, respectively, within their named routes. The Blades of Khaine model floor is rules-only. The three conditional retail rows keep null point values. Each measure remains scoped to its own evidence and inventory assumptions.

The data and view can support a separate future PPO module by joining on the preserved PPO identifiers with an explicit team-version and slate crosswalk. December eligibility is attached to the DMCC observation. Any historical PPO view needs its own cohort, eligibility, effective-date and uncertainty rules.

## Hobbyist usability test

Allow 12–15 minutes per participant. Recruit a mix of newer and experienced Kill Team hobbyists and include at least one phone session. Start on the intro, ask participants to think aloud and give them the tasks without naming the controls. Record whether they finish unassisted, where they hesitate and how they explain the result.

| Task to give the participant | What to observe |
| --- | --- |
| You are deciding whether to build a team. Explain what the page means by “Getting in” and “Keeping up.” | Describes one legal inventory versus coverage of distinct material builds. |
| Find Ratlings. Tell me how many products and physical models the estimates add beyond baseline. | Finds three products and six figures, recognises both are conditional and treats them as separate estimates. |
| Find the highest reported additional model point. Then show a team with a model lower bound. | Finds Inquisitorial Agents with 65 conditional additional figures and Blades of Khaine with a rules-only floor of at least 13 additional figures. |
| You want to know how many products to buy for Blades of Khaine. Find the assembly evidence and tell me what the table establishes. | Opens the detail, locates sources, and identifies the conditional floor of twelve additional products and explains its route assumptions. |
| Find the information that would help you check if Exodite Dragon Masters can enter your event. | Finds the companion and notices that effective eligibility timing remains uncertain. |

After the tasks, ask which numbers they would use when planning a build and what uncertainty they would verify first. Capture their wording before explaining the method.

## Visual identity and competitive overlay

The compact Blood Tax Research masthead brings the board into the first screen. Original miniature silhouette tiles are the fallback. To add a photograph with permission, place a local JPEG, PNG or WebP in `photos/` and add a record to `team-photos.json` keyed by the stable team ID. Each record has `file`, `alt`, `credit`, and `rights`, with an optional HTTPS `source`. Use the license name or contributor permission in `rights`. The build embeds the image for offline use, and the team profile shows the credit. The review build uses the original silhouettes.

The optional overlay uses the pinned final retrospective's GT+ Classified screened rows for Q3 and Q4 2026. Choose a rate, DMCC measure and historical screen. A displayed rate requires an included DMCC point for that specific measure and a PPO observation. Labels distinguish unavailable values, unresolved historical conflicts and material incompatibility. The team profile shows the historical attribution, game and pick counts and the original cohort denominator when the rate is included. Opening or changing the overlay leaves tier placements and team order as in the audit.

The overlay reads original PPO rates, including original pick-rate denominators, without rerunning the retrospective. Research narrative values are from the final Spearman results. See `review/overlay-*` for this iteration's desktop and mobile renderings.
