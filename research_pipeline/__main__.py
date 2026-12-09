"""Run the offline research pipeline with Python 3.10 or newer."""

import argparse
from pathlib import Path
from urllib.error import URLError

from .analysis import baseline_findings, baseline_report
from .capture import REPOSITORY, capture, load_json
from .datasets import BASELINE, baseline_datasets, normalize_ppo, write_bundle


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
    analyze = commands.add_parser("report", help="Reproduce historical baseline results for review")
    analyze.add_argument("file", type=Path)
    args = parser.parse_args()

    try:
        if args.command == "capture":
            manifest, created = capture(load_json(args.plan), args.directory, delay=args.delay)
            verb = "Captured" if created else "Verified cached"
            print(f"{verb} {len(manifest['responses'])} responses")
        elif args.command == "normalize":
            if bool(args.archive) != bool(args.mapping):
                parser.error("--archive and --mapping must be supplied together")
            records = baseline_datasets(BASELINE)
            if args.archive:
                records.update(normalize_ppo(args.archive, load_json(args.mapping)))
            write_bundle(args.directory, records)
            print(f"Wrote {len(records)} versioned datasets")
        else:
            if args.file.resolve().is_relative_to(REPOSITORY):
                raise ValueError("Keep the preliminary report outside the public checkout")
            report = baseline_report(baseline_findings(baseline_datasets(BASELINE)))
            with args.file.open("x", encoding="utf-8") as output:
                output.write(report)
            print(f"Wrote {args.file}")
    except (KeyError, IndexError, OSError, URLError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
