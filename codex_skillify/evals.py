"""skillify eval [--resolver] — LLM-as-judge harness."""
from __future__ import annotations

import os
from pathlib import Path

import yaml
from rich.console import Console

from .resolver import load_resolver, resolve_intent

console = Console()


def run_resolver_evals(repo_root: Path) -> tuple[int, int]:
    """Run deterministic routing tests from evals/*.yaml files.

    Each eval YAML must have a top-level ``routing_tests`` list where each
    item has ``intent`` and ``expected_skill`` keys.

    Returns:
        Tuple of (passed, failed) counts.
    """
    entries = load_resolver(repo_root)
    passed = 0
    failed = 0

    skills_root = repo_root / "skills"
    if not skills_root.exists():
        console.print("[yellow]No skills/ directory found — no routing evals to run.[/yellow]")
        return 0, 0

    for skill_dir in sorted(skills_root.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name == "_template":
            continue
        evals_dir = skill_dir / "evals"
        if not evals_dir.exists():
            continue
        for yaml_file in sorted(evals_dir.glob("*.yaml")):
            try:
                data = yaml.safe_load(yaml_file.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError as exc:
                console.print(f"[red]YAML error in {yaml_file}: {exc}[/red]")
                failed += 1
                continue

            for test in data.get("routing_tests", []):
                intent = test.get("intent", "")
                expected = test.get("expected_skill", "")
                match = resolve_intent(intent, entries)
                actual = match.name if match else "none"
                if actual == expected:
                    console.print(f"[green]PASS[/green] {yaml_file.name}: {intent!r} -> {actual}")
                    passed += 1
                else:
                    console.print(
                        f"[red]FAIL[/red] {yaml_file.name}: {intent!r} "
                        f"expected={expected!r} got={actual!r}"
                    )
                    failed += 1

    return passed, failed


def run_llm_evals(repo_root: Path) -> None:
    """Run LLM-as-judge evals using OpenAI API.

    Requires ``OPENAI_API_KEY`` to be set. Prints a skip message and returns
    cleanly when the key is absent.
    """
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        console.print("no key, skipping LLM evals")
        return

    try:
        import openai
    except ImportError:
        console.print(
            "[yellow]openai package not installed. "
            "Run: pip install codex-skillify[llm][/yellow]"
        )
        return

    client = openai.OpenAI(api_key=api_key)
    skills_root = repo_root / "skills"
    if not skills_root.exists():
        console.print("[yellow]No skills/ directory — skipping LLM evals.[/yellow]")
        return

    total_passed = 0
    total_failed = 0

    for skill_dir in sorted(skills_root.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name == "_template":
            continue
        evals_dir = skill_dir / "evals"
        if not evals_dir.exists():
            continue
        for yaml_file in sorted(evals_dir.glob("*.yaml")):
            try:
                data = yaml.safe_load(yaml_file.read_text(encoding="utf-8")) or {}
            except yaml.YAMLError as exc:
                console.print(f"[red]YAML error in {yaml_file}: {exc}[/red]")
                continue

            for case in data.get("llm_evals", []):
                prompt = case.get("prompt", "")
                expected_keywords = case.get("expected_keywords", [])
                if not prompt:
                    continue
                try:
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=256,
                    )
                    answer = response.choices[0].message.content or ""
                    missing = [kw for kw in expected_keywords if kw.lower() not in answer.lower()]
                    if not missing:
                        console.print(f"[green]PASS[/green] LLM eval: {prompt[:60]!r}")
                        total_passed += 1
                    else:
                        console.print(
                            f"[red]FAIL[/red] LLM eval: {prompt[:60]!r} "
                            f"missing keywords: {missing}"
                        )
                        total_failed += 1
                except Exception as exc:
                    console.print(f"[red]LLM eval error: {exc}[/red]")
                    total_failed += 1

    console.print(f"\nLLM evals: {total_passed} passed, {total_failed} failed")
