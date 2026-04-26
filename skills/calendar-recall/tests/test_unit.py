# Unit tests for the calendar-recall skill.
# These run by default (no marks required).

from datetime import date
from pathlib import Path
import sys

import pytest

# Import the module under test directly from the scripts directory.
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from calendar_recall import (
    date_from_path,
    event_matches_keyword,
    format_json,
    format_pretty,
    parse_event_line,
    search_keyword,
)


# ---------------------------------------------------------------------------
# parse_event_line
# ---------------------------------------------------------------------------

def test_parse_event_line_simple_bullet():
    result = parse_event_line("- Flight to Singapore")
    assert result == {"time": None, "summary": "Flight to Singapore"}


def test_parse_event_line_returns_none_for_header():
    assert parse_event_line("# 2016-05-07") is None


def test_parse_event_line_returns_none_for_blank():
    assert parse_event_line("") is None
    assert parse_event_line("   ") is None


def test_parse_event_line_with_time():
    result = parse_event_line("- 14:00 Investor brunch at Marina Bay Sands")
    assert result == {"time": "14:00", "summary": "Investor brunch at Marina Bay Sands"}


def test_parse_event_line_with_time_single_digit_hour():
    result = parse_event_line("- 9:30 Morning standup")
    assert result == {"time": "9:30", "summary": "Morning standup"}


def test_parse_event_line_non_bullet_text():
    assert parse_event_line("Some random text") is None


# ---------------------------------------------------------------------------
# event_matches_keyword
# ---------------------------------------------------------------------------

def test_event_matches_keyword_case_insensitive():
    event = {"time": None, "summary": "Flight to Singapore"}
    assert event_matches_keyword(event, "singapore") is True
    assert event_matches_keyword(event, "SINGAPORE") is True
    assert event_matches_keyword(event, "Singapore") is True


def test_event_matches_keyword_no_match():
    event = {"time": None, "summary": "Flight to Singapore"}
    assert event_matches_keyword(event, "Tokyo") is False


def test_event_matches_keyword_partial():
    event = {"time": None, "summary": "Mandarin Oriental check-in"}
    assert event_matches_keyword(event, "oriental") is True


# ---------------------------------------------------------------------------
# date_from_path
# ---------------------------------------------------------------------------

def test_date_from_path_valid():
    p = Path("2016-05-07.md")
    result = date_from_path(p)
    assert result == date(2016, 5, 7)


def test_date_from_path_malformed_returns_none():
    assert date_from_path(Path("not-a-date.md")) is None


def test_date_from_path_wrong_parts():
    assert date_from_path(Path("2016-05.md")) is None


def test_date_from_path_invalid_date_values():
    # Month 13 is invalid
    assert date_from_path(Path("2016-13-07.md")) is None


# ---------------------------------------------------------------------------
# search_keyword
# ---------------------------------------------------------------------------

def test_search_keyword_finds_matches(tmp_path):
    cal_dir = tmp_path / "calendar"
    cal_dir.mkdir()
    (cal_dir / "2016-05-07.md").write_text(
        "# 2016-05-07\n- Flight to Singapore, Mandarin Oriental check-in\n- 14:00 Investor brunch at Marina Bay Sands\n",
        encoding="utf-8",
    )
    (cal_dir / "2016-05-08.md").write_text(
        "# 2016-05-08\n- Lunch with investors at Fullerton Hotel\n",
        encoding="utf-8",
    )
    results = search_keyword(tmp_path, "Singapore")
    assert len(results) == 1
    assert results[0]["date"] == "2016-05-07"
    assert len(results[0]["events"]) == 1
    assert "Singapore" in results[0]["events"][0]["summary"]


def test_search_keyword_across_multiple_files(tmp_path):
    cal_dir = tmp_path / "calendar"
    cal_dir.mkdir()
    (cal_dir / "2016-05-07.md").write_text(
        "# 2016-05-07\n- Flight to Singapore\n",
        encoding="utf-8",
    )
    (cal_dir / "2016-05-09.md").write_text(
        "# 2016-05-09\n- Singapore investor dinner\n",
        encoding="utf-8",
    )
    results = search_keyword(tmp_path, "singapore")
    assert len(results) == 2
    dates = [r["date"] for r in results]
    assert "2016-05-07" in dates
    assert "2016-05-09" in dates


def test_search_keyword_returns_empty_when_no_match(tmp_path):
    cal_dir = tmp_path / "calendar"
    cal_dir.mkdir()
    (cal_dir / "2016-05-07.md").write_text(
        "# 2016-05-07\n- Flight to Singapore\n",
        encoding="utf-8",
    )
    results = search_keyword(tmp_path, "Tokyo")
    assert results == []


def test_search_keyword_empty_brain(tmp_path):
    cal_dir = tmp_path / "calendar"
    cal_dir.mkdir()
    results = search_keyword(tmp_path, "anything")
    assert results == []


def test_search_keyword_missing_calendar_dir(tmp_path):
    results = search_keyword(tmp_path, "anything")
    assert results == []


# ---------------------------------------------------------------------------
# format helpers
# ---------------------------------------------------------------------------

def test_format_pretty_no_results():
    assert format_pretty([]) == "No results found."


def test_format_pretty_with_results():
    results = [{"date": "2016-05-07", "events": [{"time": "14:00", "summary": "Lunch"}]}]
    output = format_pretty(results)
    assert "2016-05-07" in output
    assert "Lunch" in output
    assert "14:00" in output


def test_format_json_valid():
    import json
    results = [{"date": "2016-05-07", "events": [{"time": None, "summary": "Flight"}]}]
    output = format_json(results)
    parsed = json.loads(output)
    assert parsed[0]["date"] == "2016-05-07"
