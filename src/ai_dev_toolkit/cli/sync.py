"""CLI sub-command: ai sync."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import (
    DriftStatus,
    SyncAction,
    SyncError,
    SyncOptions,
    SyncReport,
    SyncStrategy,
)

app = typer.Typer(
    name="sync",
    help="Reconcile canonical rules and templates with local repository.",
)

console = Console(soft_wrap=True)
err_console = Console(stderr=True, soft_wrap=True)


def _render_drift_badge(status: DriftStatus) -> str:
    """Format color badge for drift status."""
    match status:
        case DriftStatus.UNCHANGED:
            return "[dim green]unchanged[/dim green]"
        case DriftStatus.UPSTREAM_UPDATE:
            return "[bold cyan]upstream_update[/bold cyan]"
        case DriftStatus.LOCAL_MODIFIED:
            return "[yellow]local_modified[/yellow]"
        case DriftStatus.CONFLICT:
            return "[bold red]conflict[/bold red]"
        case DriftStatus.MISSING_LOCAL:
            return "[bold magenta]missing_local[/bold magenta]"


def _render_action_badge(action: SyncAction) -> str:
    """Format color badge for sync action."""
    match action:
        case SyncAction.SKIPPED:
            return "[dim yellow]skipped[/dim yellow]"
        case SyncAction.SYNCED:
            return "[bold green]synced[/bold green]"
        case SyncAction.PRESERVED:
            return "[yellow]preserved[/yellow]"
        case SyncAction.CONFLICT_INCOMING:
            return "[cyan]incoming_file[/cyan]"
        case SyncAction.CONFLICT_BACKUP:
            return "[bold red]backed_up[/bold red]"
        case SyncAction.RECREATED:
            return "[green]recreated[/green]"


def _render_rich_sync_summary(report: SyncReport) -> None:
    """Render human-friendly Rich summary tables and conflict advisories."""
    if report.check_only:
        mode_str = "[bold yellow]AUDIT CHECK[/bold yellow]"
    elif report.dry_run:
        mode_str = "[bold yellow]DRY-RUN PREVIEW[/bold yellow]"
    else:
        mode_str = "[bold green]SYNCHRONIZED[/bold green]"

    title = f"[bold cyan]AI Dev Toolkit - Project Synchronization ({mode_str})[/bold cyan]"
    meta_text = (
        f"[bold]Project:[/bold] {report.project_name}  |  [bold]Target:[/bold] {report.target_dir}"
    )
    console.print(Panel(meta_text, title=title, expand=False))

    table = Table(show_header=True, header_style="bold magenta", expand=True)
    table.add_column("Status", width=17)
    table.add_column("Action", width=15)
    table.add_column("Path", style="bold", overflow="ellipsis")
    table.add_column("Details", overflow="fold")

    for f in report.files:
        s_badge = _render_drift_badge(f.status)
        a_badge = _render_action_badge(f.action)
        table.add_row(s_badge, a_badge, str(f.path), f.detail)

    console.print(table)

    console.print(
        f"\n[bold]Summary:[/bold] "
        f"[green]{report.synced_count} synced[/green], "
        f"[dim]{report.skipped_count} skipped[/dim], "
        f"[red]{report.conflict_count} conflicts[/red], "
        f"[yellow]{report.preserved_count} preserved[/yellow], "
        f"[magenta]{report.recreated_count} recreated[/magenta]"
    )

    if report.conflict_count > 0 and not report.dry_run and not report.check_only:
        console.print(
            "\n[bold yellow]Conflict Advisory:[/bold yellow] "
            "Upstream changes saved side-by-side to [cyan].incoming[/cyan] files. "
            "Review and merge manually, or re-run with [bold red]--force[/bold red] to overwrite."
        )

    if report.manifest_updated:
        console.print("[bold dim]Sync manifest updated with latest hashes.[/bold dim]")


@app.callback(invoke_without_command=True)
def sync_project(
    target_dir: Annotated[
        Path,
        typer.Argument(
            help="Target repository root.",
        ),
    ] = Path("."),
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="List proposed updates and conflicts without modifying disk.",
        ),
    ] = False,
    check: Annotated[
        bool,
        typer.Option(
            "--check",
            help="Audit repository for drift; exit code 0 if clean, 1 if drifted.",
        ),
    ] = False,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            "-f",
            help="Overwrite conflicting files (creates timestamped .bak backups).",
        ),
    ] = False,
    strategy: Annotated[
        str,
        typer.Option(
            "--strategy",
            help="Conflict resolution strategy: incoming, backup, keep.",
        ),
    ] = "incoming",
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit machine-readable SyncReport.",
        ),
    ] = False,
) -> None:
    """Synchronize canonical updates with project workspace."""
    is_json = json_output or "--json" in sys.argv

    # Validate strategy choice
    try:
        strat = SyncStrategy(strategy.lower())
    except ValueError as exc:
        msg = f"Invalid strategy '{strategy}'. Choices: incoming, backup, keep"
        if is_json:
            sys.stdout.write(json.dumps({"error": msg}, indent=2) + "\n")
        else:
            err_console.print(f"[bold red]Configuration Error:[/bold red] {msg}")
        raise typer.Exit(code=2) from exc

    options = SyncOptions(
        target_dir=target_dir,
        dry_run=dry_run,
        check_only=check,
        force=force,
        strategy=strat,
    )

    engine = SyncEngine()
    try:
        report = engine.synchronize(options)
    except SyncError as exc:
        if is_json:
            sys.stdout.write(json.dumps({"error": str(exc)}, indent=2) + "\n")
        else:
            err_console.print(f"[bold red]Sync Error:[/bold red] {exc}")
        raise typer.Exit(code=exc.exit_code) from exc

    if is_json:
        data = report.model_dump(mode="json")
        sys.stdout.write(json.dumps(data, indent=2) + "\n")
    else:
        _render_rich_sync_summary(report)

    if check and not report.is_in_sync:
        if not is_json:
            err_console.print(
                "\n[bold red]Configuration Drift Detected:[/bold red] "
                "Repository files have diverged from canonical standards."
            )
        raise typer.Exit(code=1)
