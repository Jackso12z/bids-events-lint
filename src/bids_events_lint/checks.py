"""Validation checks for BIDS-style events.tsv files."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path


REQUIRED_COLUMNS = ("onset", "duration")
RECOMMENDED_COLUMNS = ("trial_type",)


@dataclass(frozen=True)
class Finding:
    """One lint finding."""

    severity: str
    code: str
    message: str
    row: int | None = None
    column: str | None = None


@dataclass(frozen=True)
class LintResult:
    """All findings for one events.tsv file."""

    path: Path
    row_count: int
    findings: tuple[Finding, ...] = field(default_factory=tuple)

    @property
    def ok(self) -> bool:
        return all(finding.severity != "error" for finding in self.findings)


def lint_events_tsv(path: Path) -> LintResult:
    """Lint one BIDS events.tsv file."""

    findings: list[Finding] = []
    if path.suffix.lower() != ".tsv":
        findings.append(
            Finding(
                severity="warning",
                code="extension",
                message="BIDS event files usually use the .tsv extension.",
            )
        )

    fieldnames, rows = _read_tsv(path)
    normalized = {name.strip(): name for name in fieldnames}

    for column in REQUIRED_COLUMNS:
        if column not in normalized:
            findings.append(
                Finding(
                    severity="error",
                    code="missing_required_column",
                    column=column,
                    message=f"Missing required column {column!r}.",
                )
            )

    for column in RECOMMENDED_COLUMNS:
        if column not in normalized:
            findings.append(
                Finding(
                    severity="warning",
                    code="missing_recommended_column",
                    column=column,
                    message=f"Missing recommended column {column!r}.",
                )
            )

    previous_onset: float | None = None
    for row_number, row in enumerate(rows, start=2):
        onset = _parse_numeric(row, normalized.get("onset"), row_number, findings)
        duration = _parse_numeric(row, normalized.get("duration"), row_number, findings)
        if duration is not None and duration < 0:
            findings.append(
                Finding(
                    severity="error",
                    code="negative_duration",
                    row=row_number,
                    column="duration",
                    message="Duration must be non-negative.",
                )
            )
        if onset is not None and previous_onset is not None and onset < previous_onset:
            findings.append(
                Finding(
                    severity="warning",
                    code="unsorted_onset",
                    row=row_number,
                    column="onset",
                    message="Onset is earlier than the previous row.",
                )
            )
        if onset is not None:
            previous_onset = onset
        trial_type_column = normalized.get("trial_type")
        if trial_type_column and not (row.get(trial_type_column) or "").strip():
            findings.append(
                Finding(
                    severity="warning",
                    code="empty_trial_type",
                    row=row_number,
                    column="trial_type",
                    message="trial_type is empty.",
                )
            )

    if not rows:
        findings.append(
            Finding(
                severity="warning",
                code="empty_file",
                message="File contains a header but no event rows.",
            )
        )

    return LintResult(path=path, row_count=len(rows), findings=tuple(findings))


def discover_events_files(paths: list[Path]) -> list[Path]:
    """Expand files and directories into events.tsv file paths."""

    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.rglob("*_events.tsv")))
        else:
            files.append(path)
    return files


def _read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        fieldnames = list(reader.fieldnames or [])
        return fieldnames, list(reader)


def _parse_numeric(
    row: dict[str, str],
    column: str | None,
    row_number: int,
    findings: list[Finding],
) -> float | None:
    if column is None:
        return None
    value = (row.get(column) or "").strip()
    if value == "":
        findings.append(
            Finding(
                severity="error",
                code="missing_numeric_value",
                row=row_number,
                column=column,
                message=f"{column} is required and cannot be empty.",
            )
        )
        return None
    try:
        return float(value)
    except ValueError:
        findings.append(
            Finding(
                severity="error",
                code="invalid_numeric_value",
                row=row_number,
                column=column,
                message=f"{column} must be numeric, got {value!r}.",
            )
        )
        return None

