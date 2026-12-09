# PPO research pipeline

This directory contains the offline extraction and validation tools for *The Cost of Keeping Up*. It uses the Python 3.10+ standard library. The existing website serves its frozen v0.6 snapshot and requires none of these tools.

Competitive statistics obtained from PPO carry attribution to Pretentious Plastic Ops and Eric Basham, with the rankings page and exact API response URL recorded in provenance. This is independent research. The access correspondence stays outside the repository. [PPO rankings](https://www.pretentiousplasticops.com/stats/rankings)

## Discovery status

The rankings frontend and its same-origin JSON routes were reachable on 9 December 2026. The live schema is documented in [PPO public API discovery](PPO_API.md). The first analytical pass covers 12 PPO slate buckets. See the [preliminary findings](PPO_FINDINGS_2026-12-09.md) for population and minimum-game sensitivity, raw and adjusted performance, uncertainty and historical comparability.

## Reproduce the historical baseline

Run from the repository root. Use new output paths outside the checkout for later revisions.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline normalize /tmp/bloodtax-v06-tables
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline report /tmp/bloodtax-v06-findings.md
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_research_pipeline.py -v
```

The normalizer reads the existing versioned site snapshot and writes separate datasets for teams, modelling burden, kit and acquisition evidence, availability, eligibility, change events, provenance, and observation periods. It preserves the Worlds results and Q3 assessments in separate historical datasets. The v0.6 kit and acquisition dataset exposes the source rationale as evidence for later coding. It does not derive structured kit counts across the population. Availability is unknown when the source says it was unaudited. The Armageddon horizon and launch event retain their projected status.

## Capture and normalize observed PPO responses

The verified routes and study selection are in [PPO public API discovery](PPO_API.md).
A request plan is a JSON object with an exact `hosts` list and a `requests` array.
Each request declares an `id`, a public HTTPS `url`, and its `params` as strings
or lists of strings. Archive to a private directory outside the checkout. Supply
one or more completed, non-overlapping archives to the verified adapter.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline capture /path/to/plan.json /path/to/private/capture
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline normalize /path/to/private/2026-12-09-v1 \
  --ppo-archive /path/to/private/capture
PYTHONDONTWRITEBYTECODE=1 python3 -m research_pipeline report /path/to/private/ppo-findings.md \
  --ppo-bundle /path/to/private/2026-12-09-v1
```

Capture uses ordinary GETs, a two-second default delay, certificate verification
and redirects restricted to declared hosts. It validates and hashes response
bodies before publishing the private archive. Running the same plan against
an existing archive verifies checksums and reuses the cache. Use new archive
and snapshot directories for refreshes. Keep raw archives and authorization
correspondence outside the public checkout.

The snapshot preserves requested and final URLs, filter parameters, retrieval
timestamps, response hashes and the adapter methodology version. PPO rankings,
win reports, placing reports, matchup observations, team IDs and event totals
have separate tables. The Worlds and Q3 community source tables from v0.6 are
carried into the private bundle as distinct historical sources. The legacy
JSON-pointer adapter remains available through `--archive` and `--mapping`.

## Historical modelling-burden evidence

A historical assignment needs a reviewed crosswalk to the project's team ID,
dated rules and roster evidence for the relevant period, and dated kit and
acquisition evidence supporting an equivalent product requirement. The v0.6
build notes chiefly document a later scope. No assignment in the initial PPO
pass met both evidence requirements. Review the PPO findings before publishing
any explorer changes.
