"""Root CLI application for AI Dev Toolkit."""

from __future__ import annotations

import json
import platform
import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from ai_dev_toolkit import __version__
from ai_dev_toolkit.cli import doctor, init, list_cmd, sync
from ai_dev_toolkit.cli.state import CLIState
from ai_dev_toolkit.config import ConfigValidationError, load_config

app = typer.Typer(
    name="ai",
    help="AI Dev Toolkit: Cross-platform personal development infrastructure for AI coding agents.",
    no_args_is_help=True,
    invoke_without_command=True,
    add_completion=False,
)

# Register top-level commands
app.command(
    name="doctor",
    help="Inspect host environment, toolchains, runtimes, and agent readiness.",
)(doctor.doctor)
app.command(
    name="init",
    help="Bootstrap a repository with AI Dev Toolkit standards, profiles, and agent configs.",
)(init.init_project)
app.command(
    name="sync",
    help="Reconcile canonical rules and templates with local repository.",
)(sync.sync_project)
app.command(
    name="list",
    help="List available profiles, rules, skills, and agents.",
)(list_cmd.list_resources)

state = CLIState()
console = Console()
err_console = Console(stderr=True)


@app.callback()
def main(
    ctx: typer.Context,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-V",
            help="Show toolkit version and exit.",
        ),
    ] = False,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Output machine-readable JSON where supported.",
        ),
    ] = False,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            "-q",
            help="Suppress informational console output.",
        ),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option(
            "--verbose",
            "-v",
            help="Enable verbose diagnostic output.",
        ),
    ] = False,
    config_path: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            help="Custom path to configuration file.",
        ),
    ] = None,
) -> None:
    """AI Dev Toolkit CLI entry point."""
    state.is_json = json_output
    state.is_quiet = quiet
    state.is_verbose = verbose
    state.config_override_path = config_path

    if version:
        if json_output:
            payload = {
                "name": "ai-dev-toolkit",
                "version": __version__,
                "python_version": platform.python_version(),
                "platform": platform.system(),
                "architecture": platform.machine(),
            }
            sys.stdout.write(json.dumps(payload, indent=2) + "\n")
        else:
            sys.stdout.write(
                f"ai-dev-toolkit version {__version__} "
                f"(Python {platform.python_version()}, {platform.system()} {platform.machine()})\n"
            )
        raise typer.Exit(code=0)

    try:
        state.config = load_config(config_path)
    except ConfigValidationError as exc:
        err_console.print(f"[bold red]Configuration Error:[/bold red] {exc}")
        raise typer.Exit(code=2) from exc

    if ctx.invoked_subcommand is None:
        pass


if __name__ == "__main__":
    app()
