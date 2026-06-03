"""Command line interface for bids-events-lint."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from bids_events_lint.checks import discover_events_files, lint_events_tsv
from bids_events_lint.report import results_to_json, results_to_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bids-events-lint",
        description="Lint BIDS events.tsv files before neuroscience analysis.",
    )
    parser.add_argument("paths", nargs="+", type=Path, help="events.tsv files or BIDS directories.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--out", type=Path, help="Optional report output path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    files = discover_events_files(args.paths)
    if not files:
        parser.exit(2, "bids-events-lint: no events files found\n")

    results = [lint_events_tsv(path) for path in files]
    report = results_to_json(results) if args.format == "json" else results_to_markdown(results)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    sys.stdout.write(report)
    return 0 if all(result.ok for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

