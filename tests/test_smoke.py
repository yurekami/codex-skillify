"""End-to-end smoke tests: invoke the skillify CLI as a subprocess."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest


def _skillify_exe() -> list[str]:
    """Return the command prefix that invokes the skillify entry point.

    Prefers the installed console-script binary; falls back to invoking the
    Click entry point directly via python -c so the tests work even without
    PATH configured (e.g. in CI).
    """
    exe = shutil.which("skillify")
    if exe:
        return [exe]
    # Fallback: run the Click group directly
    return [
        sys.executable,
        "-c",
        "from codex_skillify.cli import main; main(standalone_mode=True)",
    ]


@pytest.mark.e2e
def test_skillify_doctor_runs():
    """skillify doctor must exit with code 0 or 1 — never a Python traceback."""
    result = subprocess.run(
        [*_skillify_exe(), "doctor"],
        capture_output=True,
        text=True,
        timeout=30,
        cwd=str(Path(__file__).parent.parent),
    )
    combined = result.stdout + result.stderr
    # Any exit code from 0-1 is acceptable; a Python traceback signals a crash
    assert "Traceback (most recent call last)" not in combined, (
        f"skillify doctor crashed with a traceback:\n{combined}"
    )
    assert result.returncode in (0, 1), (
        f"skillify doctor exited with unexpected code {result.returncode}:\n{combined}"
    )


@pytest.mark.e2e
def test_skillify_resolve_routes_singapore_query():
    """skillify resolve must identify calendar-recall for a calendar-related query.

    Uses 'find my trip' — a literal trigger phrase in AGENTS.md — embedded in
    a natural-language sentence to verify end-to-end routing.
    """
    result = subprocess.run(
        [*_skillify_exe(), "resolve", "find my trip to Singapore"],
        capture_output=True,
        text=True,
        timeout=30,
        cwd=str(Path(__file__).parent.parent),
    )
    combined = result.stdout + result.stderr
    assert "Traceback (most recent call last)" not in combined, (
        f"skillify resolve crashed:\n{combined}"
    )
    assert "calendar-recall" in combined, (
        f"Expected 'calendar-recall' in output, got:\n{combined}"
    )
