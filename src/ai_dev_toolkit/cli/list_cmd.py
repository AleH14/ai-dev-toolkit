"""CLI sub-command: ai list."""

from __future__ import annotations

import sys
from enum import StrEnum
from typing import Annotated

import typer

app = typer.Typer(
    name="list",
    help="List available profiles, rules, skills, and agents.",
)


class ListCategory(StrEnum):
    PROFILES = "profiles"
    RULES = "rules"
    SKILLS = "skills"
    AGENTS = "agents"


@app.callback(invoke_without_command=True)
def list_resources(
    category: Annotated[
        ListCategory,
        typer.Argument(
            help="Category of resources to list: profiles, rules, skills, or agents.",
        ),
    ] = ListCategory.PROFILES,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Output structured JSON list.",
        ),
    ] = False,
) -> None:
    """List toolkit resources."""
    sys.stdout.write(
        f"ai list stub for category '{category.value}': "
        "registry listing will be implemented in SPEC-004.\n"
    )
