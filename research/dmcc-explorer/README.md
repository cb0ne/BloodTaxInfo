# The Cost of Keeping Up · Explorer prototype

Open the generated `index.html` directly in a modern browser. The file contains the interface and dataset and runs offline. Evidence links lead to the original online sources. The prototype lives under `research/dmcc-explorer/` on its own branch.

## Tier-led design review

The default view is an S–D board with original typographic team emblems, alphabetic order within each tier, and a dagger on the three conditional D placements. The board uses the thresholds specified in the review brief. The 23 point-based placements in this design preview are mapped from the released increments, and Angels of Death, Blades of Khaine and Inquisitorial Agents use the brief's D placements. The original audit CSV is still required to verify those placements against the source tier fields and import the named assumptions and numerical bounds. The preview label and team details identify that limitation.

Getting in shows the baseline ranges separately. The competitive section summarises the published PPO retrospective with attribution, its evidence sensitivity and source links. Research methods and data contains the quantitative comparison as a collapsed advanced view. The linked baseline shortcut expands it. The existing evidence, search and sort controls are retained.

Team profiles show both units, product and assembly notes where the pinned research contains supporting narrative, and eligibility context linked to the companion. Bounds and unresolved values use text. Native dialogs and controls support keyboard navigation and restore focus on close.

Desktop and mobile review images are in `review/` under the `tier-` filenames.

## Dataset and future extension

Run `python3 research/dmcc-explorer/build.py` from the repository root to regenerate the committed JSON and portable HTML. Use `--check` to verify the generated files. The script reads the two audit-derived CSVs from the pinned research commit via Git. It also validates the one transcribed rules-only floor against the cited Gate 3C review. Product, rules and Classified companion URLs retain their source locators. The dataset carries source labels verbatim, plus the source PPO key and numeric identifier. Presentation labels are defined in the view.

Each record contains separate retail and model measurements, source and eligibility fields, a nullable constraint note, and explicit provenance. Coverage totals add baseline and increment within the same unit where both released points are available. Blades of Khaine carries a rules-only floor of 21 coverage figures and 13 additional figures relative to the eight-figure baseline. Numeric retail bounds for Angels of Death, Blades of Khaine and Inquisitorial Agents are unavailable in the published reference. Those cells keep the original bound label and a null point value. Research files remain read-only inputs.

The data and view can support a separate future PPO module by joining on the preserved PPO identifiers with an explicit team-version and slate crosswalk. December eligibility is attached to the DMCC observation. Any historical PPO view needs its own cohort, eligibility, effective-date and uncertainty rules.

## Hobbyist usability test

Allow 12–15 minutes per participant. Recruit a mix of newer and experienced Kill Team hobbyists and include at least one phone session. Start on the intro, ask participants to think aloud and give them the tasks without naming the controls. Record whether they finish unassisted, where they hesitate and how they explain the result.

| Task to give the participant | What to observe |
| --- | --- |
| You are deciding whether to build a team. Explain what the page means by “Getting in” and “Keeping up.” | Describes one legal inventory versus coverage of distinct material builds. |
| Find Ratlings. Tell me how many products and physical models the estimates add beyond baseline. | Finds three products and six figures, recognises both are conditional and treats them as separate estimates. |
| Find the highest reported additional model point. Then show a team with a model lower bound. | Finds Inquisitorial Agents with 65 conditional additional figures and Blades of Khaine with a rules-only floor of at least 13 additional figures. |
| You want to know how many products to buy for Blades of Khaine. Find the assembly evidence and tell me what the table establishes. | Opens the detail, locates sources, and recognises that the numeric retail bound is unavailable. |
| Find the information that would help you check if Exodite Dragon Masters can enter your event. | Finds the companion and notices that effective eligibility timing remains uncertain. |

After the tasks, ask which numbers they would use when planning a build and what uncertainty they would verify first. Capture their wording before explaining the method.
