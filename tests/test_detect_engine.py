"""Unit tests for the tool detection engine."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ai_dev_toolkit.detect.engine import DetectEngine
from ai_dev_toolkit.detect.models import (
    HealthScore,
    ToolDefinition,
    ToolStatus,
)


def test_detect_engine_registered_tools() -> None:
    """Verify standard tool definitions are registered."""
    engine = DetectEngine()
    tool_ids = engine.get_registered_tool_ids()
    assert "git" in tool_ids
    assert "python" in tool_ids
    assert "uv" in tool_ids
    assert "docker" in tool_ids
    assert len(tool_ids) == 10


def test_detect_engine_unknown_tool_raises_key_error() -> None:
    """Verify querying an unregistered tool raises KeyError."""
    engine = DetectEngine()
    with pytest.raises(KeyError):
        engine.probe_tool("completely_unknown_tool")


def test_probe_real_python_tool() -> None:
    """Verify live probing of Python runtime succeeds."""
    engine = DetectEngine()
    res = engine.probe_tool("python")
    assert res.status in {ToolStatus.ACCESSIBLE, ToolStatus.OPERATIONAL}
    assert res.executable_path is not None
    assert res.detected_version is not None
    assert len(res.detected_version) > 0


def test_probe_missing_tool() -> None:
    """Verify probing a tool not on PATH returns NOT_INSTALLED."""
    custom_tool = ToolDefinition(
        id="fake-tool",
        display_name="Fake Tool",
        executable_candidates=["definitely_does_not_exist_xyz123"],
    )
    engine = DetectEngine(tools=[custom_tool])
    res = engine.probe_tool("fake-tool")
    assert res.status == ToolStatus.NOT_INSTALLED
    assert res.executable_path is None


@patch("ai_dev_toolkit.detect.engine.resolve_executable")
@patch("ai_dev_toolkit.detect.engine.execute_probe")
def test_probe_timeout_returns_inconclusive(mock_exec: MagicMock, mock_resolve: MagicMock) -> None:
    """Verify subprocess timeout produces INCONCLUSIVE status."""
    mock_resolve.return_value = Path("/usr/bin/hanging-tool")
    mock_exec.return_value = (-1, "", "Command timed out after 5.0s")

    custom_tool = ToolDefinition(
        id="hang",
        display_name="Hanging Tool",
        executable_candidates=["hang"],
    )
    engine = DetectEngine(tools=[custom_tool])
    res = engine.probe_tool("hang")
    assert res.status == ToolStatus.INCONCLUSIVE
    assert "timed out" in (res.error_message or "")


def test_diagnose_environment_report() -> None:
    """Verify full environment diagnostic report generation."""
    engine = DetectEngine()
    report = engine.diagnose_environment()
    assert report.system.os is not None
    assert report.system.python_version is not None
    assert report.health_score in {HealthScore.HEALTHY, HealthScore.WARNING, HealthScore.CRITICAL}
    assert len(report.tools) == 10
