# The Cost of Keeping Up · Explorer prototype

Open the generated `index.html` directly in a modern browser. The file contains the interface and dataset and runs offline. Evidence links lead to the original online sources. The prototype lives under `research/dmcc-explorer/` on its own branch.

## Interface decisions

- The introduction explains “Getting in” and “Keeping up” before the comparison controls. Baseline, additional and total coverage each have a table column so readers can compare entry and flexibility separately.
- The comparison opens in alphabetical order with retail products selected. Users can switch units and sort either numeric column in either direction. Bounds and unresolved values follow point values in both directions, with alphabetic ordering for ties. Sorting is a table operation on one measure.
- Baseline and additional bars share one scale per unit across the full cohort. The table prints every value and evidence label, including zero, and uses text for bounds and missing values. Colours reinforce the baseline and additional labels.
- The evidence filter matches any displayed measure in the selected unit. “Unresolved” finds measurements without a released point or a numeric floor, including qualitative bound labels whose endpoints were withheld. The filter resets when an option does not exist in the other unit.
- The team dialog lists both units, links to the team’s rules and product/build evidence, and puts tournament eligibility in its own section. Specific build notes appear where the pinned research contains supporting narrative. The remaining teams link to the published rules and kit evidence for configuration details.
- A compact semantic table keeps the columns visible on narrow screens. Native inputs and dialog controls support keyboard navigation. The browser returns focus to the selected team when the dialog closes.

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
