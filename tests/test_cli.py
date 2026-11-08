"""Tests for the root CLI entrypoint, version, and global options."""

from __future__ import annotations

import json
import platform

from typer.testing import CliRunner

from ai_dev_toolkit import __version__
from ai_dev_toolkit.cli.main import app


def test_cli_version_flag(cli_runner: CliRunner) -> None:
    """Verify that `ai --version` outputs the version string and exits with code 0."""
    result = cli_runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout
    assert "ai-dev-toolkit" in result.stdout


def test_cli_version_short_flag(cli_runner: CliRunner) -> None:
    """Verify that `ai -V` outputs the version string and exits with code 0."""
    result = cli_runner.invoke(app, ["-V"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_cli_version_json_flag(cli_runner: CliRunner) -> None:
    """Verify that `ai --version --json` outputs structured JSON."""
    result = cli_runner.invoke(app, ["--version", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.stdout.strip())
    assert data["name"] == "ai-dev-toolkit"
    assert data["version"] == __version__
    assert data["platform"] == platform.system()
    assert "python_version" in data
    assert "architecture" in data


def test_cli_help_flag(cli_runner: CliRunner) -> None:
    """Verify that `ai --help` outputs the help screen with registered commands."""
    result = cli_runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "AI Dev Toolkit" in result.stdout
    assert "--version" in result.stdout
    assert "--json" in result.stdout


def test_cli_invalid_option(cli_runner: CliRunner) -> None:
    """Verify that unrecognized flags trigger a usage error with exit code 2."""
    result = cli_runner.invoke(app, ["--non-existent-option"])
    assert result.exit_code == 2
