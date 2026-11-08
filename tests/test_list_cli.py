"""Unit and contract tests for 'ai list' CLI sub-command."""

import json

from typer.testing import CliRunner

from ai_dev_toolkit.cli.main import app


def test_list_profiles_table(cli_runner: CliRunner) -> None:
    """Verify listing profiles in Rich table format."""
    result = cli_runner.invoke(app, ["list", "profiles"])
    assert result.exit_code == 0
    assert "Technology Profiles" in result.stdout
    assert "python" in result.stdout
    assert "docker" in result.stdout


def test_list_profiles_json(cli_runner: CliRunner) -> None:
    """Verify listing profiles in JSON format."""
    result = cli_runner.invoke(app, ["list", "profiles", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert isinstance(data, list)
    assert len(data) == 5
    names = {p["name"] for p in data}
    assert "python" in names
    assert "docker" in names


def test_list_rules_table(cli_runner: CliRunner) -> None:
    """Verify listing canonical rules in Rich table format."""
    result = cli_runner.invoke(app, ["list", "rules"])
    assert result.exit_code == 0
    assert "Canonical Engineering Rules" in result.stdout
    assert "git/conventional-commits" in result.stdout


def test_list_rules_filter_domain_json(cli_runner: CliRunner) -> None:
    """Verify filtering rules by domain with JSON output."""
    result = cli_runner.invoke(app, ["list", "rules", "--domain", "git", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert len(data) >= 2
    assert all(r["domain"] == "git" for r in data)


def test_list_rules_filter_tag_json(cli_runner: CliRunner) -> None:
    """Verify filtering rules by tag with JSON output."""
    result = cli_runner.invoke(app, ["list", "rules", "--tag", "tdd", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.stdout)
    assert len(data) >= 1
    assert all("tdd" in r["tags"] for r in data)


def test_list_skills_table_and_json(cli_runner: CliRunner) -> None:
    """Verify listing skills in table and JSON formats."""
    result_table = cli_runner.invoke(app, ["list", "skills"])
    assert result_table.exit_code == 0
    assert "Procedural Skills" in result_table.stdout
    assert "sdd-workflow" in result_table.stdout

    result_json = cli_runner.invoke(app, ["list", "skills", "--json"])
    assert result_json.exit_code == 0
    data = json.loads(result_json.stdout)
    assert any(s["id"] == "sdd-workflow" for s in data)


def test_list_agents_table_and_json(cli_runner: CliRunner) -> None:
    """Verify listing agents in table and JSON formats."""
    result_table = cli_runner.invoke(app, ["list", "agents"])
    assert result_table.exit_code == 0
    assert "Supported Agent Adapters" in result_table.stdout
    assert "copilot" in result_table.stdout
    assert "antigravity" in result_table.stdout
    assert "devin" in result_table.stdout

    result_json = cli_runner.invoke(app, ["list", "agents", "--json"])
    assert result_json.exit_code == 0
    data = json.loads(result_json.stdout)
    agent_ids = {a["id"] for a in data}
    assert agent_ids == {"copilot", "claude", "codex", "antigravity", "devin"}


def test_list_invalid_category(cli_runner: CliRunner) -> None:
    """Verify invalid category returns exit code 2."""
    result = cli_runner.invoke(app, ["list", "invalid_category"])
    assert result.exit_code == 2


def test_list_invalid_domain(cli_runner: CliRunner) -> None:
    """Verify invalid domain option returns exit code 2."""
    result = cli_runner.invoke(app, ["list", "rules", "--domain", "invalid_domain"])
    assert result.exit_code == 2
