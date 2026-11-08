"""CLI sub-command: ai init."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="init",
    help="Bootstrap a repository with AI Dev Toolkit standards, profiles, and agent configs.",
)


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
    sys.stdout.write(
        f"ai init stub for '{target_dir}': "
        "project initialization lifecycle will be implemented in SPEC-006.\n"
    )
