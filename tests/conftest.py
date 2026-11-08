"""Shared pytest fixtures and test helpers."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner


@pytest.fixture
def cli_runner() -> CliRunner:
    """Fixture providing a hermetic Typer CliRunner."""
    return CliRunner()
