"""Integration tests for the `ai doctor` CLI command."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from ai_dev_toolkit.cli.main import app


def test_doctor_full_scan_text(cli_runner: CliRunner) -> None:
    """Verify `ai doctor` outputs rich formatted diagnostic table."""
    result = cli_runner.invoke(app, ["doctor"])
    assert result.exit_code in {0, 3}
    assert "Tool" in result.stdout
    assert "Status" in result.stdout
    assert "Git" in result.stdout
    assert "Python" in result.stdout


def test_doctor_full_scan_json(cli_runner: CliRunner) -> None:
    """Verify `ai doctor --json` emits valid EnvironmentReport JSON."""
    result = cli_runner.invoke(app, ["doctor", "--json"])
    assert result.exit_code in {0, 3}
    data = json.loads(result.stdout.strip())
    assert "system" in data
    assert "health_score" in data
    assert "tools" in data
    assert isinstance(data["tools"], list)
    assert len(data["tools"]) == 10


def test_doctor_single_tool_scan(cli_runner: CliRunner) -> None:
    """Verify `ai doctor python` inspects only Python."""
    result = cli_runner.invoke(app, ["doctor", "python", "--json"])
    assert result.exit_code in {0, 3}
    data = json.loads(result.stdout.strip())
    assert len(data["tools"]) == 1
    assert data["tools"][0]["tool_id"] == "python"


def test_doctor_unknown_tool_fails_with_code_2(cli_runner: CliRunner) -> None:
    """Verify `ai doctor invalid-tool` fails with exit code 2."""
    result = cli_runner.invoke(app, ["doctor", "non-existent-tool"])
    assert result.exit_code == 2
    output = result.stdout + (result.stderr or "")
    assert "Unknown tool" in output or "non-existent-tool" in output


def test_doctor_strict_mode_flag(cli_runner: CliRunner) -> None:
    """Verify `--strict` flag returns appropriate exit code."""
    result = cli_runner.invoke(app, ["doctor", "python", "--strict"])
    # Python is installed, so single-tool check for Python should exit 0
    assert result.exit_code == 0
