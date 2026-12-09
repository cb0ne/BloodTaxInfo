# PPO research pipeline

This directory contains the offline extraction and validation tools for *The Cost of Keeping Up*. It uses the Python 3.10+ standard library. The existing website serves its frozen v0.6 snapshot and requires none of these tools.

Competitive statistics obtained from PPO carry attribution to Pretentious Plastic Ops and Eric Basham, with the rankings page and exact API response URL recorded in provenance. This is independent research. The access correspondence stays outside the repository. [PPO rankings](https://www.pretentiousplasticops.com/stats/rankings)

## Discovery status

The 9 December 2026 request to the rankings frontend received HTTP 403 from the Codex egress proxy during the HTTPS tunnel handshake. The request did not return a response from the site. The frontend and REST API have not been inspected. The pipeline tests use synthetic responses and make no claim about actual API paths, IDs, field names or access requirements.

PPO's historical start of 15 December 2023 and event-level dataslate assignment were supplied in the project brief. Coverage by ruleset, event size, geography or format has yet to be checked. The proposed primary population is GT+ events and Classified teams. Use that label only if the observed API filters and field definitions support it. Keep broader filters for a sensitivity comparison and identify any records excluded from those filters.

Once the rankings page is reachable, follow the requests made by the public frontend and inspect a small sample of the normal requests and their responses. Record the exact API hostname, endpoints, query parameters, pagination, response schemas, IDs, units and examples. Retry with a fresh request after the cloud allowlist changes. If the site uses a separate API hostname, confirm it from the frontend before requesting access. No contact with the source developer has been made. Questions that may remain after inspection include:

- What rules distinguish GT+ events, and is Classified eligibility evaluated against each event's dataslate?
- How are amended, mixed-rules or unclassified events assigned to a dataslate? Are there gaps in early or regional coverage?
- Which estimates are based on games, placements or entrants? What denominators, mirrors, ties, exclusions or missing rows apply?
- Which values are raw or adjusted, and what priors, intervals or composite components apply? Are placing, pick rate and matchup figures available at the same filter grain?
- Which faction and dataslate identifiers persist through renames or corrections, and what are the source's preferred cadence and pagination limits?

## Reproduce the historical baseline

Run from the repository root. Use new output paths outside the checkout for later revisions.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline normalize /tmp/bloodtax-v06-tables
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline report /tmp/bloodtax-v06-findings.md
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_research_pipeline.py -v
```

The normalizer reads the existing versioned site snapshot and writes separate datasets for teams, modelling burden, kit and acquisition evidence, availability, eligibility, change events, provenance, and observation periods. It preserves the Worlds results and Q3 assessments in separate historical datasets. The v0.6 kit and acquisition dataset exposes the source rationale as evidence for later coding. It does not derive structured kit counts across the population. Availability is unknown when the source says it was unaudited. The Armageddon horizon and launch event retain their projected status.

## Capture and normalize observed PPO responses

Prepare a request plan only after verifying the API routes. The plan is a JSON object with an exact `hosts` list and `requests` array. Each request has an `id`, public HTTPS `url`, and optional `params` object. Use string values or arrays of strings for repeated query parameters. Declare pages explicitly until the source pagination contract is verified. Credentialed requests and private responses are outside this pipeline.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline capture /path/to/verified-plan.json /path/to/private/dated-capture
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline normalize /path/to/private/dated-bundle \
  --archive /path/to/private/dated-capture --mapping /path/to/verified-field-map.json
```

Captures use ordinary GETs, a two-second delay between requests, and HTTPS with certificate validation. Redirects stay within the declared hosts. A failed request ends the run without a partial archive. An existing capture for the same request plan is checksum-verified and reused. Use a new directory for a refresh. Keep request plans, raw archives and analytical bundles outside the public checkout. Retain the verified mapping alongside the capture or in version control if it contains only public schema definitions.

A field map declares a `methodology_version` and `datasets` array. Each entry specifies the target `dataset`, the capture `request` ID, the `records` JSON pointer to an array, and a `fields` object mapping normalized names to JSON pointers relative to a record. Optional `percent_fields` convert documented 0–100 values to fractions. See the synthetic plan and mapping in [the tests](../tests/test_research_pipeline.py) for an example independent of PPO's live schema.

Available tables distinguish PPO faction identifiers, dataslate identifiers and optional effective dates, competitive statistics, and matchup statistics. Source IDs, exact query parameters, retrieval timestamps, response and mapping hashes, and methodology versions are recorded. A missing field in a declared mapping fails validation so schema drift is visible. Explicit nulls remain missing. Rates use 0–1 and counts are nonnegative integers. Raw win rate, Bayesian estimate, uncertainty bounds, composite score and rank, placing rate, pick rate, entrants and match count are separate fields. Add only mappings for meanings and units verified from the source.

## Review before republishing the analysis

Use a reviewed faction crosswalk and documented product and rules equivalence for any dataslate comparison against a later modelling classification. The pipeline does not join by name, infer dataslate from an event date, or carry v0.6 classifications backwards. Compare metrics within one verified filter set and dataslate at a time. Report denominators, missingness, classification confidence, sensitivity to population and minimum sample thresholds, and the effect of restricting the analysis to verified comparable team-period pairs. Avoid causal or individual safety inference.

The baseline report reproduces Worlds and Q3 comparisons and gives descriptive checks for representation, figurine family, and sensitivity. PPO-based findings, historical comparability, and stability remain untested pending verified responses. Review those findings before altering the public explorer. The intended public integration uses reviewed, frozen analytical snapshots with selectable periods and no live PPO requests from visitors' browsers.
