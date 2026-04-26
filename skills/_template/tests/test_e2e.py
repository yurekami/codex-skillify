# E2E tests for {{NAME}} skill
# Replace {{NAME}} with the actual skill name when scaffolding.

import subprocess
import sys
from pathlib import Path

import pytest


SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
SKILL_MD = Path(__file__).parent.parent / "SKILL.md"


def _script_path():
    candidates = list(SCRIPTS_DIR.glob("*.py"))
    assert candidates, f"No script found in {SCRIPTS_DIR}"
    return candidates[0]


@pytest.mark.e2e
def test_skill_md_frontmatter_is_present():
    """SKILL.md must exist and contain a YAML frontmatter block."""
    assert SKILL_MD.exists(), "SKILL.md is missing"
    content = SKILL_MD.read_text(encoding="utf-8")
    assert content.startswith("---"), "SKILL.md must start with YAML frontmatter (---)"
    assert content.count("---") >= 2, "SKILL.md frontmatter must have opening and closing ---"


@pytest.mark.e2e
def test_script_is_executable():
    """The skill script must be runnable as a Python script."""
    result = subprocess.run(
        [sys.executable, str(_script_path()), "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
