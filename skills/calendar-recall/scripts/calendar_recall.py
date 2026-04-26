#!/usr/bin/env python3
"""
calendar_recall — brain-first historical calendar lookup.

Reads calendar files from BRAIN_ROOT/calendar/YYYY-MM-DD.md and returns
matching events without any network requests.

Usage:
    python scripts/calendar_recall.py search <keyword> [--json] [--brain-root PATH]
    python scripts/calendar_recall.py list <YYYY-MM-DD> [--json] [--brain-root PATH]

Lane rule: this script is for events older than 48 hours.
Live calendar APIs are ONLY for future events or the last 48 hours.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def _default_brain_root() -> Path:
    """Return the default brain root: $BRAIN_ROOT env var or <repo_root>/brain."""
    repo_root = Path(__file__).resolve().parent.parent.parent.parent
    default = repo_root / "brain"
    return Path(os.environ.get("BRAIN_ROOT", str(default)))


# ---------------------------------------------------------------------------
# Pure functions (exported for tests)
# ---------------------------------------------------------------------------

def parse_event_line(line: str) -> dict | None:
    """Parse a single markdown bullet line into an event dict.

    Returns {"time": str|None, "summary": str} or None for non-event lines
    (headers, blank lines, non-bullet lines).
    """
    stripped = line.strip()
    if not stripped.startswith("- "):
        return None
    content = stripped[2:].strip()
    if not content:
        return None
    # Detect optional time prefix: "14:00 Some event" or "9:30 Lunch"
    parts = content.split(" ", 1)
    if len(parts) == 2:
        candidate = parts[0]
        # Time tokens contain exactly one ":" with digits on both sides
        colon_idx = candidate.find(":")
        if colon_idx > 0:
            before = candidate[:colon_idx]
            after = candidate[colon_idx + 1:]
            if before.isdigit() and after.isdigit():
                return {"time": candidate, "summary": parts[1]}
    return {"time": None, "summary": content}


def event_matches_keyword(event: dict, kw: str) -> bool:
    """Case-insensitive substring match on event summary."""
    return kw.lower() in event["summary"].lower()


def date_from_path(p: Path) -> date | None:
    """Parse a date from a filename stem (YYYY-MM-DD). Returns None if malformed."""
    stem = p.stem
    parts = stem.split("-")
    if len(parts) != 3:
        return None
    y, m, d = parts
    if not (len(y) == 4 and len(m) == 2 and len(d) == 2):
        return None
    if not (y.isdigit() and m.isdigit() and d.isdigit()):
        return None
    try:
        return date(int(y), int(m), int(d))
    except ValueError:
        return None


def search_keyword(brain_root: Path, kw: str) -> list[dict]:
    """Search all calendar files for events matching kw.

    Returns a list of {"date": "YYYY-MM-DD", "events": [...]} dicts,
    sorted by date ascending. Only dates with at least one matching event
    are included.
    """
    cal_dir = brain_root / "calendar"
    if not cal_dir.is_dir():
        return []

    results = []
    for md_file in sorted(cal_dir.glob("*.md")):
        parsed_date = date_from_path(md_file)
        if parsed_date is None:
            continue
        matches = []
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = md_file.read_text(encoding="latin-1")
        for line in text.splitlines():
            event = parse_event_line(line)
            if event and event_matches_keyword(event, kw):
                matches.append(event)
        if matches:
            results.append({"date": str(parsed_date), "events": matches})

    return results


def list_date(brain_root: Path, date_str: str) -> list[dict]:
    """Return all events for a given YYYY-MM-DD date string."""
    cal_dir = brain_root / "calendar"
    md_file = cal_dir / f"{date_str}.md"
    if not md_file.exists():
        return []
    events = []
    try:
        text = md_file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = md_file.read_text(encoding="latin-1")
    for line in text.splitlines():
        event = parse_event_line(line)
        if event:
            events.append(event)
    if not events:
        return []
    return [{"date": date_str, "events": events}]


def format_pretty(results: list[dict]) -> str:
    """Format results as human-readable text."""
    if not results:
        return "No results found."
    lines = []
    for day in results:
        lines.append(f"{day['date']}:")
        for ev in day["events"]:
            if ev["time"]:
                lines.append(f"  {ev['time']}  {ev['summary']}")
            else:
                lines.append(f"  - {ev['summary']}")
    return "\n".join(lines)


def format_json(results: list[dict]) -> str:
    """Format results as a JSON string."""
    return json.dumps(results, indent=2)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="calendar_recall",
        description=(
            "Brain-first historical calendar lookup. "
            "Reads BRAIN_ROOT/calendar/YYYY-MM-DD.md files. "
            "Use only for events older than 48 hours."
        ),
    )
    parser.add_argument(
        "--brain-root",
        type=Path,
        default=None,
        metavar="PATH",
        help="Override the brain root directory (default: $BRAIN_ROOT or <repo>/brain)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    search_p = sub.add_parser("search", help="Search events by keyword")
    search_p.add_argument("keyword", help="Case-insensitive keyword to search for")
    search_p.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output results as JSON instead of human-readable text",
    )

    list_p = sub.add_parser("list", help="List all events on a specific date")
    list_p.add_argument("date", help="Date in YYYY-MM-DD format")
    list_p.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output results as JSON instead of human-readable text",
    )

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    brain_root: Path = args.brain_root if args.brain_root else _default_brain_root()

    if args.command == "search":
        results = search_keyword(brain_root, args.keyword)
    elif args.command == "list":
        results = list_date(brain_root, args.date)
    else:
        parser.print_help()
        sys.exit(1)

    if args.as_json:
        print(format_json(results))
    else:
        print(format_pretty(results))


if __name__ == "__main__":
    main()
