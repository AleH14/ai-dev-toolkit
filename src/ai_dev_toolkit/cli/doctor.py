"""CLI sub-command: ai doctor."""

from __future__ import annotations

import json
import sys
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ai_dev_toolkit.detect.engine import DetectEngine
from ai_dev_toolkit.detect.models import (
    EnvironmentReport,
    HealthScore,
    ToolStatus,
)

app = typer.Typer(
    name="doctor",
    help="Inspect host environment, toolchains, runtimes, and agent readiness.",
)

console = Console()
err_console = Console(stderr=True)


def _get_status_badge(status: ToolStatus) -> str:
    """Returns color-coded badge string for tool status."""
    match status:
        case ToolStatus.OPERATIONAL:
            return "[bold green]OPERATIONAL[/bold green]"
        case ToolStatus.AUTHENTICATED:
            return "[bold green]AUTHENTICATED[/bold green]"
        case ToolStatus.ACCESSIBLE:
            return "[green]ACCESSIBLE[/green]"
        case ToolStatus.INSTALLED:
            return "[yellow]INSTALLED[/yellow]"
        case ToolStatus.NOT_INSTALLED:
            return "[dim red]NOT INSTALLED[/dim red]"
        case ToolStatus.INCONCLUSIVE:
            return "[bold red]INCONCLUSIVE[/bold red]"


def _render_rich_report(report: EnvironmentReport) -> None:
    """Renders human-friendly diagnostic table and summary."""
    sys_meta = report.system
    banner_text = (
        f"[bold]OS:[/bold] {sys_meta.os} ({sys_meta.release}, {sys_meta.architecture})  |  "
        f"[bold]Python:[/bold] {sys_meta.python_version} ({sys_meta.python_runtime})"
    )
    panel = Panel(banner_text, title="[bold cyan]Environment Diagnostics[/bold cyan]", expand=False)
    console.print(panel)

    table = Table(show_header=True, header_style="bold magenta", expand=True)
    table.add_column("Tool", style="bold", width=16)
    table.add_column("Status", width=16)
    table.add_column("Version", width=14)
    table.add_column("Path", style="dim", overflow="ellipsis")
    table.add_column("Details", overflow="fold")

    for tool in report.tools:
        badge = _get_status_badge(tool.status)
        version = tool.detected_version or "-"
        path_str = str(tool.executable_path) if tool.executable_path else "-"
        table.add_row(tool.display_name, badge, version, path_str, tool.details)

    console.print(table)

    # Health score display
    match report.health_score:
        case HealthScore.HEALTHY:
            score_text = (
                "[bold green]HEALTHY[/bold green] - All examined toolchains are operational."
            )
        case HealthScore.WARNING:
            score_text = (
                "[bold yellow]WARNING[/bold yellow] - "
                "Some optional tools are uninstalled or need authentication."
            )
        case HealthScore.CRITICAL:
            score_text = (
                "[bold red]CRITICAL[/bold red] - "
                "Core developer prerequisites (git, python, uv) are missing."
            )

    console.print(f"\n[bold]Overall Health:[/bold] {score_text}")

    # Remediation suggestions for uninstalled tools
    missing = [t for t in report.tools if t.status == ToolStatus.NOT_INSTALLED]
    if missing:
        console.print("\n[bold yellow]Remediation Recommendations:[/bold yellow]")
        for tool in missing:
            guide = f" ({tool.install_guide_url})" if tool.install_guide_url else ""
            cmd = (
                f" -> [cyan]{tool.suggested_install_command}[/cyan]"
                if tool.suggested_install_command
                else ""
            )
            console.print(f"  • [bold]{tool.display_name}[/bold]{guide}{cmd}")


@app.callback(invoke_without_command=True)
def doctor(
    ctx: typer.Context,
    tool_name: Annotated[
        str | None,
        typer.Argument(
            help="Optional specific tool to diagnose (e.g. 'uv', 'docker', 'python').",
        ),
    ] = None,
    strict: Annotated[
        bool,
        typer.Option(
            "--strict",
            help="Fail with exit code 3 if any inspected tool is NOT_INSTALLED or INCONCLUSIVE.",
        ),
    ] = False,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit machine-readable JSON array of ToolDetectionResult.",
        ),
    ] = False,
) -> None:
    """Diagnose local developer environment readiness."""
    engine = DetectEngine()
    registered_ids = engine.get_registered_tool_ids()

    if tool_name is not None and tool_name not in registered_ids:
        err_console.print(
            f"[bold red]Error:[/bold red] Unknown tool '{tool_name}'. "
            f"Available tools: {', '.join(registered_ids)}"
        )
        raise typer.Exit(code=2)

    is_json = json_output or "--json" in sys.argv

    report = engine.diagnose_environment(specific_tool=tool_name)

    if is_json:
        data = report.model_dump(mode="json")
        sys.stdout.write(json.dumps(data, indent=2) + "\n")
    else:
        _render_rich_report(report)

    has_issues = any(
        t.status in {ToolStatus.NOT_INSTALLED, ToolStatus.INCONCLUSIVE} for t in report.tools
    )
    if strict and has_issues:
        raise typer.Exit(code=3)
