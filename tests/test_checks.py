from pathlib import Path

from bids_events_lint.checks import discover_events_files, lint_events_tsv


def test_clean_events_file_passes(tmp_path: Path):
    path = tmp_path / "sub-01_task-test_events.tsv"
    path.write_text(
        "onset\tduration\ttrial_type\n0.0\t1.0\tcue\n1.0\t0.5\tstim\n",
        encoding="utf-8",
    )

    result = lint_events_tsv(path)

    assert result.ok
    assert result.row_count == 2
    assert result.findings == ()


def test_missing_duration_is_error(tmp_path: Path):
    path = tmp_path / "sub-01_task-test_events.tsv"
    path.write_text("onset\ttrial_type\n0.0\tcue\n", encoding="utf-8")

    result = lint_events_tsv(path)

    assert not result.ok
    assert result.findings[0].code == "missing_required_column"


def test_negative_duration_is_error(tmp_path: Path):
    path = tmp_path / "sub-01_task-test_events.tsv"
    path.write_text("onset\tduration\ttrial_type\n0.0\t-1\tcue\n", encoding="utf-8")

    result = lint_events_tsv(path)

    assert not result.ok
    assert any(finding.code == "negative_duration" for finding in result.findings)


def test_discover_events_files(tmp_path: Path):
    events = tmp_path / "sub-01_task-test_events.tsv"
    other = tmp_path / "notes.tsv"
    events.write_text("onset\tduration\n0\t1\n", encoding="utf-8")
    other.write_text("hello\n", encoding="utf-8")

    assert discover_events_files([tmp_path]) == [events]

