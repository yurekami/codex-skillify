"""skillify doctor [--fix] — 10-check health report."""
from __future__ import annotations

from pathlib import Path

from rich.console import Console
from rich.table import Table

from .audit import AuditReport, run_audit
from .scaffold import regenerate_agents_md

console = Console()


def run_doctor(repo_root: Path, fix: bool = False) -> AuditReport:
    """Run all 10 checks and print a rich report.

    Args:
        repo_root: Repository root.
        fix: When True, regenerate AGENTS.md resolver/lanes blocks from
             skill frontmatter before running checks.

    Returns:
        :class:`~codex_skillify.audit.AuditReport` with results.
    """
    if fix:
        console.print("[bold]Regenerating AGENTS.md from skill frontmatter...[/bold]")
        regenerate_agents_md(repo_root)
        console.print("[green]AGENTS.md updated.[/green]\n")

    report = run_audit(repo_root)

    table = Table(title="skillify doctor", show_header=True, header_style="bold cyan")
    table.add_column("Status", style="bold", width=8)
    table.add_column("Message")

    for failure in report.failures:
        table.add_row("[red]FAIL[/red]", failure)

    for warning in report.warnings:
        table.add_row("[yellow]WARN[/yellow]", warning)

    if report.ok and not report.warnings:
        table.add_row("[green]OK[/green]", "All checks passed.")

    console.print(table)

    if report.ok:
        console.print("\n[green]doctor: all checks passed[/green]")
    else:
        console.print(
            f"\n[red]doctor: {len(report.failures)} failure(s), "
            f"{len(report.warnings)} warning(s)[/red]"
        )

    return report
