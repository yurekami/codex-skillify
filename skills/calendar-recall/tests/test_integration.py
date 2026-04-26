# Integration tests for the calendar-recall skill.
# These run the actual CLI via subprocess and assert on stdout.

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "calendar_recall.py"


def _run(args: list[str], brain_root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--brain-root", str(brain_root)] + args,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _make_brain(tmp_path: Path) -> Path:
    """Create a small fake brain repo with realistic data."""
    cal_dir = tmp_path / "brain" / "calendar"
    cal_dir.mkdir(parents=True)

    # Normal UTF-8 file
    (cal_dir / "2016-05-07.md").write_text(
        "# 2016-05-07\n"
        "- Flight to Singapore, Mandarin Oriental check-in\n"
        "- 14:00 Investor brunch at Marina Bay Sands\n",
        encoding="utf-8",
    )

    # Windows line endings (CRLF)
    (cal_dir / "2016-05-08.md").write_bytes(
        b"# 2016-05-08\r\n"
        b"- Lunch with investors at Fullerton Hotel\r\n"
    )

    # Unicode content (non-ASCII characters)
    (cal_dir / "2016-06-15.md").write_text(
        "# 2016-06-15\n"
        "- Dinner at 東京 (Tokyo) with team\n"
        "- 20:00 カイセキ meeting\n",
        encoding="utf-8",
    )

    # Event spanning near-midnight (late evening)
    (cal_dir / "2016-07-04.md").write_text(
        "# 2016-07-04\n"
        "- 23:45 Late-night hackathon kickoff, continues past midnight\n",
        encoding="utf-8",
    )

    return tmp_path / "brain"


@pytest.mark.integration
def test_search_json_returns_valid_json(tmp_path):
    """CLI search --json must return valid, parseable JSON."""
    brain = _make_brain(tmp_path)
    result = _run(["search", "Singapore", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["date"] == "2016-05-07"


@pytest.mark.integration
def test_search_crlf_file_parsed_correctly(tmp_path):
    """Files with Windows CRLF line endings must be parsed correctly."""
    brain = _make_brain(tmp_path)
    result = _run(["search", "Fullerton", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert len(data) == 1
    assert data[0]["date"] == "2016-05-08"
    assert "Fullerton Hotel" in data[0]["events"][0]["summary"]


@pytest.mark.integration
def test_search_unicode_content(tmp_path):
    """Files with Unicode content must be parsed correctly."""
    brain = _make_brain(tmp_path)
    result = _run(["search", "Tokyo", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert len(data) == 1
    assert data[0]["date"] == "2016-06-15"


@pytest.mark.integration
def test_list_date_json(tmp_path):
    """CLI list command must return all events for the given date as JSON."""
    brain = _make_brain(tmp_path)
    result = _run(["list", "2016-05-07", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert len(data) == 1
    assert data[0]["date"] == "2016-05-07"
    assert len(data[0]["events"]) == 2


@pytest.mark.integration
def test_no_match_returns_empty_json(tmp_path):
    """A keyword with no matches must return an empty JSON array."""
    brain = _make_brain(tmp_path)
    result = _run(["search", "NORESULT_XYZ", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert data == []


@pytest.mark.integration
def test_late_night_event_parsed(tmp_path):
    """Events with 23:xx times near midnight must be parsed with correct time."""
    brain = _make_brain(tmp_path)
    result = _run(["search", "hackathon", "--json"], brain)
    assert result.returncode == 0, f"stderr: {result.stderr}"
    data = json.loads(result.stdout)
    assert len(data) == 1
    ev = data[0]["events"][0]
    assert ev["time"] == "23:45"
    assert "hackathon" in ev["summary"].lower()
