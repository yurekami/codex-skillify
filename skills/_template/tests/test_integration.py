# Integration tests for {{NAME}} skill
# Replace {{NAME}} with the actual skill name when scaffolding.

import subprocess
import sys
from pathlib import Path

import pytest


SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"


def _script_path():
    candidates = list(SCRIPTS_DIR.glob("*.py"))
    assert candidates, f"No script found in {SCRIPTS_DIR}"
    return candidates[0]


@pytest.mark.integration
def test_script_exits_zero_with_help():
    """Running the script with --help must exit 0."""
    result = subprocess.run(
        [sys.executable, str(_script_path()), "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"--help failed:\n{result.stderr}"


@pytest.mark.integration
def test_script_produces_output_with_help():
    """--help must produce non-empty stdout."""
    result = subprocess.run(
        [sys.executable, str(_script_path()), "--help"],
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip(), "--help produced no output"
