"""CLI sub-command: ai sync."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="sync",
    help="Reconcile canonical rules and templates with local repository.",
)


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
            help="Exit with code 4 if drift or unmerged changes are detected.",
        ),
    ] = False,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit machine-readable SyncReport.",
        ),
    ] = False,
) -> None:
    """Synchronize canonical updates with project workspace."""
    sys.stdout.write(
        f"ai sync stub for '{target_dir}': "
        "synchronization engine will be implemented in SPEC-007.\n"
    )
