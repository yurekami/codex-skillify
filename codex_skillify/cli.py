"""Click-based `skillify` entry point."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import click
from rich.console import Console

console = Console()


def _repo_root() -> Path:
    """Return the repo root: directory containing AGENTS.md, searching upward."""
    here = Path.cwd()
    for candidate in [here, *here.parents]:
        if (candidate / "AGENTS.md").exists():
            return candidate
    return here


@click.group()
def main() -> None:
    """Skillify: turn every Codex CLI failure into a tested skill."""


@main.command("new")
@click.argument("name")
def cmd_new(name: str) -> None:
    """Scaffold a new skill from _template/."""
    from .scaffold import scaffold_skill

    repo_root = _repo_root()
    try:
        skill_dir = scaffold_skill(repo_root, name)
        console.print(f"[green]Created[/green] {skill_dir}")
        console.print(
            f"Next: edit [bold]{skill_dir / 'SKILL.md'}[/bold], "
            f"implement [bold]scripts/{name}.py[/bold], "
            "then run [bold]skillify doctor[/bold]."
        )
    except FileExistsError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)
    except FileNotFoundError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)


@main.command("doctor")
@click.option("--fix", is_flag=True, default=False, help="Regenerate AGENTS.md from frontmatter.")
def cmd_doctor(fix: bool) -> None:
    """Run 10-check health report."""
    from .doctor import run_doctor

    repo_root = _repo_root()
    report = run_doctor(repo_root, fix=fix)
    sys.exit(0 if report.ok else 1)


@main.command("resolve")
@click.argument("intent")
def cmd_resolve(intent: str) -> None:
    """Print the best matching skill name for INTENT, or 'none'."""
    from .resolver import load_resolver, resolve_intent

    repo_root = _repo_root()
    entries = load_resolver(repo_root)
    match = resolve_intent(intent, entries)
    click.echo(match.name if match else "none")


@main.command("eval")
@click.option("--resolver", "resolver_only", is_flag=True, default=False,
              help="Run only deterministic routing evals (no LLM key required).")
def cmd_eval(resolver_only: bool) -> None:
    """Run LLM-as-judge evals, or --resolver for routing-only evals."""
    from .evals import run_llm_evals, run_resolver_evals

    repo_root = _repo_root()

    if resolver_only:
        passed, failed = run_resolver_evals(repo_root)
        console.print(f"\nResolver evals: {passed} passed, {failed} failed")
        sys.exit(0 if failed == 0 else 1)
    else:
        run_llm_evals(repo_root)
        # Also run resolver evals as a bonus
        passed, failed = run_resolver_evals(repo_root)
        console.print(f"\nResolver evals: {passed} passed, {failed} failed")
        sys.exit(0 if failed == 0 else 1)


@main.command("test")
@click.argument("extra_args", nargs=-1)
def cmd_test(extra_args: tuple[str, ...]) -> None:
    """Alias for pytest."""
    result = subprocess.run(["pytest", *extra_args])
    sys.exit(result.returncode)


@main.command("smoke")
def cmd_smoke() -> None:
    """Alias for pytest -m e2e."""
    result = subprocess.run(["pytest", "-m", "e2e"])
    sys.exit(result.returncode)
