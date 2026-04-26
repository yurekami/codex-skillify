#!/usr/bin/env python3
"""
{{NAME}} — deterministic skill script.

Replace {{NAME}}, {{DESCRIPTION}}, and the subcommand logic with the real
implementation when scaffolding via `skillify new <name>`.

Usage:
    python scripts/{{NAME}}.py <subcommand> [args] [--json]

Subcommands:
    search <keyword>   Search for entries matching keyword
    list <date>        List entries for a given date (YYYY-MM-DD)

Options:
    --json             Output results as JSON instead of human-readable text
    --brain-root PATH  Override the brain root directory
"""

import argparse
import json
import os
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def _default_brain_root() -> Path:
    repo_root = Path(__file__).parent.parent.parent.parent
    return Path(os.environ.get("BRAIN_ROOT", str(repo_root / "brain")))


# ---------------------------------------------------------------------------
# Pure functions (exported for tests)
# ---------------------------------------------------------------------------

def parse_entry_line(line: str) -> dict | None:
    """Parse a single markdown bullet line into an entry dict.

    Returns {"time": str|None, "summary": str} or None for non-bullet lines.
    """
    stripped = line.strip()
    if not stripped.startswith("- "):
        return None
    content = stripped[2:].strip()
    # Detect optional time prefix like "14:00 " or "9:30 "
    parts = content.split(" ", 1)
    if len(parts) == 2 and ":" in parts[0] and parts[0].replace(":", "").isdigit():
        return {"time": parts[0], "summary": parts[1]}
    return {"time": None, "summary": content}


def entry_matches_keyword(entry: dict, kw: str) -> bool:
    """Case-insensitive substring match on entry summary."""
    return kw.lower() in entry["summary"].lower()


def date_from_path(p: Path) -> str | None:
    """Parse YYYY-MM-DD from filename stem. Returns None if malformed."""
    stem = p.stem
    parts = stem.split("-")
    if len(parts) != 3:
        return None
    y, m, d = parts
    if len(y) == 4 and len(m) == 2 and len(d) == 2 and y.isdigit() and m.isdigit() and d.isdigit():
        return stem
    return None


def search_keyword(brain_root: Path, kw: str) -> list[dict]:
    """Search all calendar files for entries matching kw.

    Returns [{"date": "YYYY-MM-DD", "events": [{"time": ..., "summary": ...}]}]
    sorted by date ascending.
    """
    cal_dir = brain_root / "calendar"
    if not cal_dir.is_dir():
        return []
    results = []
    for md_file in sorted(cal_dir.glob("*.md")):
        date_str = date_from_path(md_file)
        if date_str is None:
            continue
        matches = []
        for line in md_file.read_text(encoding="utf-8").splitlines():
            entry = parse_entry_line(line)
            if entry and entry_matches_keyword(entry, kw):
                matches.append(entry)
        if matches:
            results.append({"date": date_str, "events": matches})
    return results


def list_date(brain_root: Path, date_str: str) -> list[dict]:
    """Return all events for a given YYYY-MM-DD date."""
    cal_dir = brain_root / "calendar"
    md_file = cal_dir / f"{date_str}.md"
    if not md_file.exists():
        return []
    events = []
    for line in md_file.read_text(encoding="utf-8").splitlines():
        entry = parse_entry_line(line)
        if entry:
            events.append(entry)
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
            time_prefix = f"  {ev['time']}  " if ev["time"] else "  - "
            lines.append(f"{time_prefix}{ev['summary']}")
    return "\n".join(lines)


def format_json(results: list[dict]) -> str:
    """Format results as JSON string."""
    return json.dumps(results, indent=2)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="{{NAME}}",
        description="{{DESCRIPTION}}",
    )
    parser.add_argument(
        "--brain-root",
        type=Path,
        default=None,
        help="Override the brain root directory (default: $BRAIN_ROOT or ./brain)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output results as JSON",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    search_p = sub.add_parser("search", help="Search entries by keyword")
    search_p.add_argument("keyword", help="Keyword to search for")

    list_p = sub.add_parser("list", help="List entries for a date")
    list_p.add_argument("date", help="Date in YYYY-MM-DD format")

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    brain_root = args.brain_root if args.brain_root else _default_brain_root()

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
