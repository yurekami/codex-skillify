"""check-resolvable + DRY audit, called by doctor."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .resolver import load_resolver


@dataclass
class AuditReport:
    ok: bool
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _skill_dirs(repo_root: Path) -> list[Path]:
    skills_root = repo_root / "skills"
    if not skills_root.exists():
        return []
    return [
        d for d in skills_root.iterdir()
        if d.is_dir() and d.name != "_template"
    ]


def _load_frontmatter(skill_dir: Path) -> dict | None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None
    content = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return None
    try:
        return yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        return None


def run_audit(repo_root: Path) -> AuditReport:
    """Run all 10 doctor checks against *repo_root*.

    Returns an :class:`AuditReport` with ``.ok``, ``.failures``,
    and ``.warnings`` populated.
    """
    failures: list[str] = []
    warnings: list[str] = []

    skill_dirs = _skill_dirs(repo_root)
    entries = load_resolver(repo_root)
    resolver_names = {e.name for e in entries}

    agents_md = repo_root / "AGENTS.md"
    agents_md_text = agents_md.read_text(encoding="utf-8") if agents_md.exists() else ""

    # DRY tracking (check 8)
    seen_triggers: dict[str, str] = {}          # trigger_lower -> first skill name
    seen_lanes: dict[tuple[str, str], str] = {}  # (domain, scope) -> first skill name

    for skill_dir in skill_dirs:
        name = skill_dir.name

        def fail(msg: str) -> None:
            failures.append(f"{name}: {msg}")

        def warn(msg: str) -> None:
            warnings.append(f"{name}: {msg}")

        # Check 1: SKILL.md with valid YAML frontmatter
        fm = _load_frontmatter(skill_dir)
        if fm is None:
            fail("check 1: SKILL.md missing or invalid YAML frontmatter")
        else:
            # Check 8a: duplicate triggers (DRY)
            for trigger in fm.get("triggers", []):
                tl = trigger.lower()
                if tl in seen_triggers:
                    fail(f"check 8: trigger {trigger!r} duplicates skill '{seen_triggers[tl]}'")
                else:
                    seen_triggers[tl] = name

            # Check 8b: duplicate lanes (DRY)
            lane = fm.get("lane", {})
            if lane:
                domain = lane.get("domain", "")
                scope = lane.get("scope", "")
                key = (domain, scope)
                if domain and scope:
                    if key in seen_lanes:
                        fail(
                            f"check 8: lane ({domain!r}, {scope!r}) "
                            f"duplicates skill '{seen_lanes[key]}'"
                        )
                    else:
                        seen_lanes[key] = name

        # Check 2: script path exists and is .py
        if fm is not None:
            script_rel = fm.get("script", "")
            if not script_rel:
                fail("check 2: 'script' key missing from frontmatter")
            else:
                script_path = skill_dir / script_rel
                if not script_path.exists():
                    fail(f"check 2: script {script_rel!r} not found")
                elif script_path.suffix != ".py":
                    fail(f"check 2: script {script_rel!r} is not a .py file")

        # Check 3: tests/test_unit.py with at least one test_ function
        unit_test = skill_dir / "tests" / "test_unit.py"
        if not unit_test.exists():
            fail("check 3: tests/test_unit.py missing")
        else:
            content = unit_test.read_text(encoding="utf-8")
            if not re.search(r"def test_", content):
                fail("check 3: tests/test_unit.py has no test_ functions")

        # Check 4: tests/test_integration.py exists
        if not (skill_dir / "tests" / "test_integration.py").exists():
            fail("check 4: tests/test_integration.py missing")

        # Check 5: evals/ contains at least one *.yaml
        evals_dir = skill_dir / "evals"
        if not evals_dir.exists() or not list(evals_dir.glob("*.yaml")):
            fail("check 5: evals/*.yaml missing")

        # Check 6: skill name appears in AGENTS.md resolver block
        if name not in resolver_names:
            fail("check 6: skill not in AGENTS.md resolver block")

        # Check 7: skill name appears in tests/test_resolver.py
        test_resolver = repo_root / "tests" / "test_resolver.py"
        if not test_resolver.exists():
            warn("check 7: tests/test_resolver.py not found (will be checked when created)")
        else:
            tr_content = test_resolver.read_text(encoding="utf-8")
            if f"'{name}'" not in tr_content and f'"{name}"' not in tr_content:
                fail("check 7: skill name not found in tests/test_resolver.py")

        # Check 9: tests/test_e2e.py exists
        if not (skill_dir / "tests" / "test_e2e.py").exists():
            fail("check 9: tests/test_e2e.py missing")

        # Check 10: scripts/*.py must not hardcode 'brain/' paths
        scripts_dir = skill_dir / "scripts"
        if scripts_dir.exists():
            for script_file in scripts_dir.glob("*.py"):
                code = script_file.read_text(encoding="utf-8")
                if re.search(r"""["']brain/""", code):
                    fail(
                        f"check 10: {script_file.name} hardcodes 'brain/' path"
                        " -- use path_for()"
                    )

    return AuditReport(ok=len(failures) == 0, failures=failures, warnings=warnings)
