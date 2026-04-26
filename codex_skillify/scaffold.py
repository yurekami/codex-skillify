"""skillify new <name> — scaffold a skill from _template/."""
from __future__ import annotations

import re
import shutil
from pathlib import Path

_RESOLVER_START = "<!-- skillify:resolver:start -->"
_RESOLVER_END = "<!-- skillify:resolver:end -->"
_LANES_START = "<!-- skillify:lanes:start -->"
_LANES_END = "<!-- skillify:lanes:end -->"

_DEFAULT_TRIGGERS = f"{{{{NAME}}}} lookup, {{{{NAME}}}} search"
_DEFAULT_DESCRIPTION = "Auto-scaffolded skill."

_HEADER_ROW = "| Skill | Triggers (intent phrases) | Domain | Script |"
_HEADER_SEP = "|---|---|---|---|"


def _sub(text: str, name: str) -> str:
    text = text.replace("{{NAME}}", name)
    text = text.replace("{{DESCRIPTION}}", _DEFAULT_DESCRIPTION)
    text = text.replace("{{TRIGGERS}}", f'"{name} lookup", "{name} search"')
    return text


def scaffold_skill(repo_root: Path, name: str) -> Path:
    """Copy _template/ to skills/<name>/, substitute placeholders, update AGENTS.md.

    Args:
        repo_root: Repo root directory.
        name: Skill slug (lowercase-hyphenated).

    Returns:
        Path to the newly created skill directory.

    Raises:
        FileExistsError: If skills/<name>/ already exists.
        FileNotFoundError: If skills/_template/ does not exist.
    """
    template_dir = repo_root / "skills" / "_template"
    skill_dir = repo_root / "skills" / name

    if not template_dir.exists():
        raise FileNotFoundError(f"Template directory not found: {template_dir}")
    if skill_dir.exists():
        raise FileExistsError(f"Skill already exists: {skill_dir}")

    shutil.copytree(str(template_dir), str(skill_dir))

    # Substitute placeholders in every text file
    for path in skill_dir.rglob("*"):
        if path.is_file():
            try:
                original = path.read_text(encoding="utf-8")
                replaced = _sub(original, name)
                if replaced != original:
                    path.write_text(replaced, encoding="utf-8")
            except UnicodeDecodeError:
                pass  # skip binary files

    _append_to_agents_md(repo_root, name)
    return skill_dir


def _append_to_agents_md(repo_root: Path, name: str) -> None:
    agents_md = repo_root / "AGENTS.md"
    if not agents_md.exists():
        return

    content = agents_md.read_text(encoding="utf-8")
    triggers_cell = f'"{name} lookup", "{name} search"'
    new_row = f"| {name} | {triggers_cell} | {name} | `skills/{name}/scripts/{name.replace('-', '_')}.py` |"

    # Insert row before resolver end marker
    content = content.replace(
        _RESOLVER_END,
        new_row + "\n" + _RESOLVER_END,
    )

    # Insert lane entry before lanes end marker
    new_lane_row = f"| {name} | all | local brain repo |"
    content = content.replace(
        _LANES_END,
        new_lane_row + "\n" + _LANES_END,
    )

    agents_md.write_text(content, encoding="utf-8")


def regenerate_agents_md(repo_root: Path) -> None:
    """Rewrite AGENTS.md resolver + lanes blocks from skill SKILL.md frontmatter.

    Only content between the start/end markers is replaced; surrounding
    markdown is preserved.

    Args:
        repo_root: Repo root directory.
    """
    import yaml  # local import to avoid top-level hard dep at import time

    skills_root = repo_root / "skills"
    agents_md = repo_root / "AGENTS.md"
    if not agents_md.exists():
        return

    content = agents_md.read_text(encoding="utf-8")

    resolver_rows: list[str] = [
        "| Skill | Triggers (intent phrases) | Domain | Script |",
        "|---|---|---|---|",
    ]
    lane_sections: dict[str, list[str]] = {}  # domain -> list of skill rows

    if skills_root.exists():
        for skill_dir in sorted(skills_root.iterdir()):
            if not skill_dir.is_dir() or skill_dir.name == "_template":
                continue
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.exists():
                continue
            fm_match = re.match(
                r"^---\s*\n(.*?)\n---", skill_md.read_text(encoding="utf-8"), re.DOTALL
            )
            if not fm_match:
                continue
            try:
                fm = yaml.safe_load(fm_match.group(1)) or {}
            except yaml.YAMLError:
                continue

            name = fm.get("name", skill_dir.name)
            triggers_list = fm.get("triggers", [])
            triggers_cell = ", ".join(f'"{t}"' for t in triggers_list)
            script = fm.get("script", f"scripts/{name}.py")
            lane = fm.get("lane", {})
            domain = lane.get("domain", name) if lane else name

            resolver_rows.append(
                f"| {name} | {triggers_cell} | {domain} | `skills/{name}/{script}` |"
            )

            if lane:
                scope = lane.get("scope", "all")
                source = lane.get("source", "local brain repo")
                lane_sections.setdefault(domain, []).append(
                    f"| {name} | {scope} | {source} |"
                )

    # Rebuild resolver block
    new_resolver = (
        _RESOLVER_START
        + "\n"
        + "\n".join(resolver_rows)
        + "\n"
        + _RESOLVER_END
    )
    content = re.sub(
        re.escape(_RESOLVER_START) + r".*?" + re.escape(_RESOLVER_END),
        new_resolver,
        content,
        flags=re.DOTALL,
    )

    # Rebuild lanes block
    lanes_lines: list[str] = []
    for domain, rows in lane_sections.items():
        lanes_lines.append(f"### {domain}")
        lanes_lines.append("| Skill | Time domain | Source of truth |")
        lanes_lines.append("|---|---|---|")
        lanes_lines.extend(rows)

    new_lanes = (
        _LANES_START
        + "\n"
        + "\n".join(lanes_lines)
        + "\n"
        + _LANES_END
    )
    content = re.sub(
        re.escape(_LANES_START) + r".*?" + re.escape(_LANES_END),
        new_lanes,
        content,
        flags=re.DOTALL,
    )

    agents_md.write_text(content, encoding="utf-8")
