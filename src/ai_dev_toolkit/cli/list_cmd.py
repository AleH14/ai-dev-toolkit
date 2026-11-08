"""CLI sub-command: ai list."""

from __future__ import annotations

import json
import sys
from enum import StrEnum
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.profiles.engine import ProfileRegistry
from ai_dev_toolkit.rules.models import RuleDomain
from ai_dev_toolkit.rules.registry import RulesRegistry
from ai_dev_toolkit.skills.definitions import STANDARD_SKILLS

app = typer.Typer(
    name="list",
    help="List available profiles, rules, skills, and agents.",
)

console = Console()
err_console = Console(stderr=True)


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
    domain: Annotated[
        RuleDomain | None,
        typer.Option(
            "--domain",
            "-d",
            help=(
                "Filter rules by domain (core, standards, git, security, "
                "testing, documentation, communication, agent_behavior)."
            ),
        ),
    ] = None,
    tag: Annotated[
        str | None,
        typer.Option(
            "--tag",
            "-t",
            help="Filter rules by tag (e.g. 'git', 'security', 'tdd').",
        ),
    ] = None,
    json_output: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit machine-readable JSON list of resources.",
        ),
    ] = False,
) -> None:
    """List toolkit profiles, canonical rules, skills, or agents."""
    is_json = json_output or "--json" in sys.argv

    if category == ListCategory.PROFILES:
        profile_registry = ProfileRegistry()
        profiles = profile_registry.list_profiles()
        if is_json:
            data = [p.model_dump(mode="json") for p in profiles]
            sys.stdout.write(json.dumps(data, indent=2) + "\n")
        else:
            table = Table(title="Technology Profiles", header_style="bold magenta")
            table.add_column("Name", style="bold cyan", no_wrap=True)
            table.add_column("Display Name", no_wrap=True)
            table.add_column("Required Tools", style="green")
            table.add_column("Rules", justify="right", no_wrap=True)
            table.add_column("Extends", style="dim")
            for p in profiles:
                table.add_row(
                    p.name,
                    p.display_name,
                    ", ".join(p.required_tools) or "(none)",
                    str(len(p.included_rules)),
                    ", ".join(p.extends) or "(none)",
                )
            console.print(table)

    elif category == ListCategory.RULES:
        rules_registry = RulesRegistry()
        rules = rules_registry.list_rules(domain=domain, tag=tag)
        if is_json:
            data = [r.model_dump(mode="json") for r in rules]
            sys.stdout.write(json.dumps(data, indent=2) + "\n")
        else:
            table = Table(title="Canonical Engineering Rules", header_style="bold magenta")
            table.add_column("ID", style="bold cyan", no_wrap=True)
            table.add_column("Domain", style="yellow", no_wrap=True)
            table.add_column("Title")
            table.add_column("Tags", style="dim")
            table.add_column("Mandatory", justify="center", no_wrap=True)
            for r in rules:
                table.add_row(
                    r.id,
                    r.domain.value,
                    r.title,
                    ", ".join(r.tags),
                    "[bold green]Yes[/bold green]" if r.mandatory else "[dim]No[/dim]",
                )
            console.print(table)

    elif category == ListCategory.SKILLS:
        skills = STANDARD_SKILLS
        if is_json:
            data = [s.model_dump(mode="json") for s in skills]
            sys.stdout.write(json.dumps(data, indent=2) + "\n")
        else:
            table = Table(title="Procedural Skills", header_style="bold magenta")
            table.add_column("ID", style="bold cyan", no_wrap=True)
            table.add_column("Display Name", no_wrap=True)
            table.add_column("Supported Agents", style="green")
            table.add_column("Description")
            for s in skills:
                table.add_row(
                    s.id,
                    s.display_name,
                    ", ".join(s.supported_agents),
                    s.description,
                )
            console.print(table)

    elif category == ListCategory.AGENTS:
        registry = AdapterRegistry()
        agents = registry.list_adapters()
        if is_json:
            data = [a.model_dump(mode="json") for a in agents]
            sys.stdout.write(json.dumps(data, indent=2) + "\n")
        else:
            table = Table(title="Supported Agent Adapters", header_style="bold magenta")
            table.add_column("ID", style="bold cyan", no_wrap=True)
            table.add_column("Display Name", no_wrap=True)
            table.add_column("Config File", style="green")
            table.add_column("Description")
            for a in agents:
                table.add_row(
                    a.id,
                    a.display_name,
                    str(a.config_file_path),
                    a.description,
                )
            console.print(table)
