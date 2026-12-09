"""Run the offline research pipeline with Python 3.10 or newer."""

import argparse
from pathlib import Path
from urllib.error import URLError

from .analysis import baseline_findings, baseline_report
from .capture import REPOSITORY, capture, load_json
from .datasets import BASELINE, baseline_datasets, normalize_ppo, write_bundle
from .ppo import public_datasets
from .ppo_report import ppo_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fetch = commands.add_parser("capture", help="Archive declared public JSON requests outside the checkout")
    fetch.add_argument("plan", type=Path)
    fetch.add_argument("directory", type=Path)
    fetch.add_argument("--delay", type=float, default=2)
    normalize = commands.add_parser("normalize", help="Create separate versioned observation datasets")
    normalize.add_argument("directory", type=Path)
    normalize.add_argument("--archive", type=Path)
    normalize.add_argument("--mapping", type=Path)
    normalize.add_argument(
        "--ppo-archive", action="append", type=Path, default=[],
        help="Add an archive in the verified public PPO schema (repeatable)",
    )
    analyze = commands.add_parser("report", help="Reproduce historical baseline results for review")
    analyze.add_argument("file", type=Path)
    analyze.add_argument("--ppo-bundle", type=Path, help="Report on a normalized PPO snapshot")
    args = parser.parse_args()

    try:
        if args.command == "capture":
            manifest, created = capture(load_json(args.plan), args.directory, delay=args.delay)
            verb = "Captured" if created else "Verified cached"
            print(f"{verb} {len(manifest['responses'])} responses")
        elif args.command == "normalize":
            if bool(args.archive) != bool(args.mapping):
                parser.error("--archive and --mapping must be supplied together")
            if args.archive and args.ppo_archive:
                parser.error("Use either a mapped archive or public PPO archives")
            records = baseline_datasets(BASELINE)
            if args.archive:
                records.update(normalize_ppo(args.archive, load_json(args.mapping)))
            if args.ppo_archive:
                records.update(public_datasets(args.ppo_archive))
            write_bundle(args.directory, records)
            print(f"Wrote {len(records)} versioned datasets")
        else:
            if args.file.resolve().is_relative_to(REPOSITORY):
                raise ValueError("Keep the preliminary report outside the public checkout")
            if args.ppo_bundle:
                tables = (
                    "rankings", "event_totals", "team_ids", "win_rates", "placing_rates",
                    "public_provenance", "event_list_coverage", "matchup_sample",
                )
                data = {}
                for table in tables:
                    name = "ppo_" + table
                    dataset = load_json(args.ppo_bundle / (name + ".json"))
                    if dataset["schema_version"] != 1:
                        raise ValueError(f"Unsupported snapshot schema for {name}")
                    data[name] = dataset["records"]
                report = ppo_report(data)
            else:
                report = baseline_report(baseline_findings(baseline_datasets(BASELINE)))
            with args.file.open("x", encoding="utf-8") as output:
                output.write(report)
            print(f"Wrote {args.file}")
    except (KeyError, IndexError, OSError, URLError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
