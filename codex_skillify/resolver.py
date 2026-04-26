"""Parse AGENTS.md resolver/lanes blocks and route intents to skills."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SkillEntry:
    name: str
    triggers: list[str]
    domain: str
    script: str
    path: Path  # absolute path to skill directory


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

_RESOLVER_RE = re.compile(
    r"<!-- skillify:resolver:start -->(.*?)<!-- skillify:resolver:end -->",
    re.DOTALL,
)

_ROW_RE = re.compile(
    r"^\|\s*(?P<name>[^|]+?)\s*\|\s*(?P<triggers>[^|]+?)\s*\|\s*(?P<domain>[^|]+?)\s*\|\s*(?P<script>[^|]+?)\s*\|$"
)


def _parse_triggers(raw: str) -> list[str]:
    """Split a triggers cell into individual phrases, stripping quotes."""
    parts = [t.strip().strip('"') for t in raw.split(",")]
    return [p for p in parts if p]


def load_resolver(repo_root: Path) -> list[SkillEntry]:
    """Parse AGENTS.md and return all SkillEntry objects.

    Args:
        repo_root: Root directory of the repo (contains AGENTS.md).

    Returns:
        List of :class:`SkillEntry` parsed from the resolver table.
    """
    agents_md = repo_root / "AGENTS.md"
    if not agents_md.exists():
        return []

    content = agents_md.read_text(encoding="utf-8")
    match = _RESOLVER_RE.search(content)
    if not match:
        return []

    entries: list[SkillEntry] = []
    for line in match.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("| Skill"):
            continue
        # skip separator rows like |---|---|---|---|
        if re.match(r"^\|[-| ]+\|$", line):
            continue
        m = _ROW_RE.match(line)
        if not m:
            continue
        name = m.group("name").strip()
        triggers = _parse_triggers(m.group("triggers"))
        domain = m.group("domain").strip()
        script_raw = m.group("script").strip().strip("`")
        skill_path = repo_root / "skills" / name
        entries.append(
            SkillEntry(
                name=name,
                triggers=triggers,
                domain=domain,
                script=script_raw,
                path=skill_path,
            )
        )
    return entries


def resolve_intent(intent: str, entries: list[SkillEntry]) -> SkillEntry | None:
    """Return the first SkillEntry whose triggers match *intent*.

    Matching is case-insensitive substring search.

    Args:
        intent: Free-text query from the user.
        entries: List returned by :func:`load_resolver`.

    Returns:
        First matching :class:`SkillEntry`, or ``None``.
    """
    intent_lower = intent.lower()
    for entry in entries:
        for trigger in entry.triggers:
            if trigger.lower() in intent_lower:
                return entry
    return None
