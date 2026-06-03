# Contributing

Good first issues:

- Add common warning checks for public BIDS examples.
- Improve Markdown and JSON report fields.
- Add examples for EEG, iEEG, MEG, and fMRI event tables.

Run checks locally:

```bash
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest
```

