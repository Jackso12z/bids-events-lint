"""Lint BIDS events.tsv files before neuroscience analysis."""

from bids_events_lint.checks import Finding, LintResult, lint_events_tsv

__all__ = ["Finding", "LintResult", "lint_events_tsv"]

__version__ = "0.1.0"

