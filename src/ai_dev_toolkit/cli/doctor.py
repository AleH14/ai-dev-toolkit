"""CLI sub-command: ai doctor."""

from __future__ import annotations

import sys
from typing import Annotated

import typer

app = typer.Typer(
    name="doctor",
    help="Inspect host environment, toolchains, runtimes, and agent readiness.",
)


@app.callback(invoke_without_command=True)
def doctor(
    tool_name: Annotated[
        str | None,
        typer.Argument(
            help="Optional specific tool to diagnose (e.g. 'uv', 'docker').",
        ),
    ] = None,
    strict: Annotated[
        bool,
        typer.Option(
            "--strict",
            help="Fail with exit code 3 if any tool is NOT_INSTALLED or INCONCLUSIVE.",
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
    target = f" for '{tool_name}'" if tool_name else ""
    sys.stdout.write(
        f"ai doctor stub{target}: tool inspection engine will be implemented in SPEC-003.\n"
    )

