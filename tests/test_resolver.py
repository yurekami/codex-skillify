"""Resolver routing eval: verify intents route to the correct skill."""
from __future__ import annotations

import pytest
from pathlib import Path

from codex_skillify.resolver import load_resolver, resolve_intent


# ---------------------------------------------------------------------------
# Parametrized routing cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("intent,expected_skill", [
    # --- 5 positive matches for calendar-recall ---
    # These use the exact trigger substrings that exist in AGENTS.md:
    # 'historical calendar lookup', 'find my trip', 'when did I go to X',
    # 'events older than 48h'
    ("please do a historical calendar lookup for 2019", "calendar-recall"),
    ("find my trip to Tokyo from last year", "calendar-recall"),
    ("I need a historical calendar lookup", "calendar-recall"),
    ("can you find my trip notes from 2016", "calendar-recall"),
    ("these events older than 48h are missing", "calendar-recall"),

    # --- 5 negative matches (should NOT route to calendar-recall) ---
    ("completely unrelated query about the weather today", None),
    ("what is the capital of France", None),
    ("write me a haiku about mountains", None),
    ("schedule a meeting for next Tuesday", None),
    ("remind me to call Alice tomorrow", None),

    # --- 5 edge cases ---
    # case insensitivity: trigger is 'historical calendar lookup'
    ("HISTORICAL CALENDAR LOOKUP", "calendar-recall"),
    # leading/trailing whitespace around a matching intent
    ("  find my trip  ", "calendar-recall"),
    # mixed casing of trigger
    ("Find My Trip to Barcelona", "calendar-recall"),
    # trigger embedded mid-sentence with surrounding text
    ("please run historical calendar lookup going back to 2010", "calendar-recall"),
    # partial word overlap that should NOT match (no trigger substring present)
    ("history of ancient Rome", None),
])
def test_resolver_routes_correctly(intent: str, expected_skill: str | None, repo_root: Path):
    """Resolver must map intent to the expected skill, or None when no skill applies."""
    entries = load_resolver(repo_root)
    match = resolve_intent(intent, entries)
    if expected_skill is None:
        assert match is None, (
            f"Expected no match for {intent!r} but got {match.name!r}"
        )
    else:
        assert match is not None, (
            f"Expected skill {expected_skill!r} for {intent!r} but got no match"
        )
        assert match.name == expected_skill, (
            f"Expected {expected_skill!r} but routed to {match.name!r} for {intent!r}"
        )


# ---------------------------------------------------------------------------
# Structural checks on loaded entries
# ---------------------------------------------------------------------------

def test_load_resolver_returns_entries(repo_root: Path):
    """load_resolver must return at least one SkillEntry."""
    entries = load_resolver(repo_root)
    assert len(entries) > 0, "No entries found in AGENTS.md resolver block"


def test_calendar_recall_entry_has_expected_fields(repo_root: Path):
    """calendar-recall entry must expose name, triggers, domain, script, path."""
    entries = load_resolver(repo_root)
    names = [e.name for e in entries]
    assert "calendar-recall" in names, "calendar-recall not in resolver entries"
    entry = next(e for e in entries if e.name == "calendar-recall")
    assert entry.triggers, "calendar-recall must have at least one trigger"
    assert entry.domain, "calendar-recall must have a domain"
    assert entry.script, "calendar-recall must have a script path"
    assert entry.path is not None, "calendar-recall must have a skill path"


def test_resolve_intent_returns_none_for_empty_string(repo_root: Path):
    """Empty intent string must not crash and must return None."""
    entries = load_resolver(repo_root)
    result = resolve_intent("", entries)
    assert result is None


def test_resolve_intent_returns_none_for_empty_entries():
    """Passing an empty entries list must return None gracefully."""
    result = resolve_intent("find my trip", [])
    assert result is None
