# bids-events-lint

`bids-events-lint` is a tiny command line checker for BIDS `events.tsv` files.
It catches common event-table problems before preprocessing, modeling, or review.

## Checks

- required `onset` and `duration` columns
- recommended `trial_type` column
- numeric onset and duration values
- non-negative duration values
- onset rows that appear out of order
- empty event tables and empty trial labels

## Install

```bash
pip install bids-events-lint
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Check one file:

```bash
bids-events-lint sub-01_task-demo_events.tsv
```

Check a BIDS directory recursively:

```bash
bids-events-lint ./bids-dataset --format json --out events-lint.json
```

## Why this exists

Small event-table mistakes can silently shift trial labels, remove conditions, or
break downstream statistics. This project gives labs and maintainers a simple
preflight step that runs in CI and produces readable reports.

## Contributing

Synthetic fixtures and examples from public toy datasets are welcome. Please do
not commit participant data or private experiment exports.

## License

MIT

