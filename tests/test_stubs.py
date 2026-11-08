"""Tests for sub-command router registrations and option validation."""

from __future__ import annotations

from typer.testing import CliRunner

from ai_dev_toolkit.cli.main import app


def test_doctor_stub_help(cli_runner: CliRunner) -> None:
    """Verify `ai doctor --help` displays expected options."""
    result = cli_runner.invoke(app, ["doctor", "--help"])
    assert result.exit_code == 0
    assert "--strict" in result.stdout
    assert "--json" in result.stdout


def test_doctor_stub_execution(cli_runner: CliRunner) -> None:
    """Verify `ai doctor` execution outputs stub notice."""
    result = cli_runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "doctor" in result.stdout.lower()


def test_init_stub_help(cli_runner: CliRunner) -> None:
    """Verify `ai init --help` displays expected options."""
    result = cli_runner.invoke(app, ["init", "--help"])
    assert result.exit_code == 0
    assert "--profile" in result.stdout or "-p" in result.stdout
    assert "--agent" in result.stdout or "-a" in result.stdout
    assert "--dry-run" in result.stdout


def test_init_stub_execution(cli_runner: CliRunner) -> None:
    """Verify `ai init` execution outputs stub notice."""
    result = cli_runner.invoke(app, ["init"])
    assert result.exit_code == 0
    assert "init" in result.stdout.lower()


def test_sync_stub_help(cli_runner: CliRunner) -> None:
    """Verify `ai sync --help` displays expected options."""
    result = cli_runner.invoke(app, ["sync", "--help"])
    assert result.exit_code == 0
    assert "--dry-run" in result.stdout
    assert "--check" in result.stdout


def test_sync_stub_execution(cli_runner: CliRunner) -> None:
    """Verify `ai sync` execution outputs stub notice."""
    result = cli_runner.invoke(app, ["sync"])
    assert result.exit_code == 0
    assert "sync" in result.stdout.lower()


def test_list_stub_help(cli_runner: CliRunner) -> None:
    """Verify `ai list --help` displays expected options."""
    result = cli_runner.invoke(app, ["list", "--help"])
    assert result.exit_code == 0
    assert "--json" in result.stdout


def test_list_stub_execution(cli_runner: CliRunner) -> None:
    """Verify `ai list profiles` execution outputs stub notice."""
    result = cli_runner.invoke(app, ["list", "profiles"])
    assert result.exit_code == 0
    assert "list" in result.stdout.lower()
