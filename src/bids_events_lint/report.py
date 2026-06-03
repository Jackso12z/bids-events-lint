"""Report rendering for BIDS event lint results."""

from __future__ import annotations

import json
from dataclasses import asdict

from bids_events_lint.checks import LintResult


def results_to_json(results: list[LintResult]) -> str:
    payload = {
        "ok": all(result.ok for result in results),
        "files": [
            {
                "path": str(result.path),
                "ok": result.ok,
                "row_count": result.row_count,
                "findings": [asdict(finding) for finding in result.findings],
            }
            for result in results
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def results_to_markdown(results: list[LintResult]) -> str:
    lines = [
        "# BIDS Events Lint Report",
        "",
        f"- Files checked: {len(results)}",
        f"- Status: {'PASS' if all(result.ok for result in results) else 'FAIL'}",
        "",
    ]
    for result in results:
        lines.extend(
            [
                f"## {result.path}",
                "",
                f"- Rows: {result.row_count}",
                f"- Status: {'PASS' if result.ok else 'FAIL'}",
                "",
            ]
        )
        if not result.findings:
            lines.append("No findings.")
            lines.append("")
            continue
        lines.append("| Severity | Code | Row | Column | Message |")
        lines.append("| --- | --- | ---: | --- | --- |")
        for finding in result.findings:
            lines.append(
                "| {severity} | {code} | {row} | {column} | {message} |".format(
                    severity=finding.severity,
                    code=finding.code,
                    row="" if finding.row is None else finding.row,
                    column="" if finding.column is None else finding.column,
                    message=finding.message.replace("|", "\\|"),
                )
            )
        lines.append("")
    return "\n".join(lines)

