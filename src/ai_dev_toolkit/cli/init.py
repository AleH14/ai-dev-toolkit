"""CLI sub-command: ai init."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ai_dev_toolkit.init.models import FileAction, InitError, InitializationReport, InitOptions
from ai_dev_toolkit.init.orchestrator import InitOrchestrator

app = typer.Typer(
    name="init",
    help="Bootstrap a repository with AI Dev Toolkit standards, profiles, and agent configs.",
)

console = Console()
err_console = Console(stderr=True)


def _render_action_badge(action: FileAction) -> str:
    """Format color-coded badge for file actions."""
    match action:
        case FileAction.CREATED:
            return "[bold green]created[/bold green]"
        case FileAction.SKIPPED:
            return "[dim yellow]skipped[/dim yellow]"
        case FileAction.OVERWRITTEN:
            return "[bold red]overwritten[/bold red]"
        case FileAction.BACKED_UP:
            return "[cyan]backed up[/cyan]"


def _render_rich_summary(report: InitializationReport) -> None:
    """Render human-friendly Rich summary tables and next steps."""
    mode_str = (
        "[bold yellow]DRY-RUN PREVIEW[/bold yellow]"
        if report.dry_run
        else "[bold green]INITIALIZED[/bold green]"
    )
    title = f"[bold cyan]AI Dev Toolkit - Project Initialization ({mode_str})[/bold cyan]"

    meta_text = (
        f"[bold]Project:[/bold] {report.project_name}  |  "
        f"[bold]Target:[/bold] {report.target_dir}\n"
        f"[bold]Profiles:[/bold] {', '.join(report.profiles)}  |  "
        f"[bold]Agents:[/bold] {', '.join(report.agents)}"
    )
    console.print(Panel(meta_text, title=title, expand=False))

    table = Table(show_header=True, header_style="bold magenta", expand=True)
    table.add_column("Action", width=14)
    table.add_column("Path", style="bold", overflow="ellipsis")
    table.add_column("Origin", style="dim", width=24)
    table.add_column("Details", overflow="fold")

    for op in report.operations:
        badge = _render_action_badge(op.action)
        table.add_row(badge, str(op.path), op.generator, op.detail)

    console.print(table)

    # Summary counts
    console.print(
        f"\n[bold]Summary:[/bold] "
        f"[green]{report.created_count} created[/green], "
        f"[yellow]{report.skipped_count} skipped[/yellow], "
        f"[cyan]{report.backed_up_count} backed up[/cyan]"
    )

    if not report.dry_run:
        if report.manifest_path:
            console.print(f"[bold dim]Sync Manifest:[/bold dim] {report.manifest_path}")
        if report.config_path:
            console.print(f"[bold dim]Project Config:[/bold dim] {report.config_path}")

        console.print("\n[bold cyan]Next Steps:[/bold cyan]")
        console.print("  1. Review generated canonical blueprints and agent instructions.")
        console.print("  2. Run [bold green]ai doctor[/bold green] to verify dependencies.")
        console.print("  3. Run [bold green]ai sync[/bold green] to maintain rules.")


@app.callback(invoke_without_command=True)
def init_project(
    target_dir: Annotated[
        Path,
        typer.Argument(
            help="Target repository root.",
        ),
    ] = Path("."),
    profiles: Annotated[
        list[str] | None,
        typer.Option(
            "--profile",
            "-p",
            help="Technology profile(s) to apply (e.g. -p python -p docker).",
        ),
    ] = None,
    agents: Annotated[
        list[str] | None,
        typer.Option(
            "--agent",
            "-a",
            help="AI Agent adapter(s) to target (e.g. -a copilot -a claude).",
        ),
    ] = None,
    all_agents: Annotated[
        bool,
        typer.Option(
            "--all-agents",
            help="Configure all supported AI coding agents.",
        ),
    ] = False,
    name: Annotated[
        str | None,
        typer.Option(
            "--name",
            "-n",
            help="Override project name [default: inferred from directory name].",
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            "-f",
            help="Overwrite existing files (creates timestamped .bak backups).",
        ),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Preview file generation without writing to disk.",
        ),
    ] = False,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit machine-readable InitializationReport.",
        ),
    ] = False,
) -> None:
    """Initialize a target repository."""
    is_json = json_output or "--json" in sys.argv

    options = InitOptions(
        target_dir=target_dir,
        project_name=name,
        profiles=profiles or [],
        agents=agents or [],
        all_agents=all_agents,
        dry_run=dry_run,
        force=force,
    )

    orchestrator = InitOrchestrator()
    try:
        report = orchestrator.initialize(options)
    except InitError as exc:
        if is_json:
            err_payload = {"error": str(exc)}
            sys.stdout.write(json.dumps(err_payload, indent=2) + "\n")
        else:
            err_console.print(f"[bold red]Initialization Error:[/bold red] {exc}")
        raise typer.Exit(code=exc.exit_code) from exc

    if is_json:
        data = report.model_dump(mode="json")
        sys.stdout.write(json.dumps(data, indent=2) + "\n")
    else:
        _render_rich_summary(report)
