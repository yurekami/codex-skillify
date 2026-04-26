# Unit tests for {{NAME}} skill
# Replace {{NAME}} with the actual skill name when scaffolding.
# These tests should run by default (no marks required).

import importlib
import sys
from pathlib import Path


def _load_script():
    """Load the skill script module from the scripts/ directory."""
    scripts_dir = Path(__file__).parent.parent / "scripts"
    # The scaffolder substitutes {{NAME}} in the filename.
    candidates = list(scripts_dir.glob("*.py"))
    assert candidates, f"No script found in {scripts_dir}"
    spec = importlib.util.spec_from_file_location("skill_script", candidates[0])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_script_is_importable():
    """The skill script must be importable without side effects."""
    mod = _load_script()
    assert mod is not None


def test_script_has_main_guard(tmp_path):
    """The script file must contain an if __name__ == '__main__' guard."""
    scripts_dir = Path(__file__).parent.parent / "scripts"
    candidates = list(scripts_dir.glob("*.py"))
    assert candidates, "No script found"
    source = candidates[0].read_text(encoding="utf-8")
    assert "__main__" in source, "Script must have an if __name__ == '__main__' guard"
