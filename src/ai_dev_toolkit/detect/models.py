"""Data models for developer tool discovery and health diagnostics."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class ToolStatus(StrEnum):
    """Standardized 6-tier classification for tool readiness."""

    NOT_INSTALLED = "not_installed"
    INSTALLED = "installed"
    ACCESSIBLE = "accessible"
    AUTHENTICATED = "authenticated"
    OPERATIONAL = "operational"
    INCONCLUSIVE = "inconclusive"


class HealthScore(StrEnum):
    """Overall environment health assessment."""

    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"


class ToolDefinition(BaseModel):
    """Declarative specification for discovering and verifying a developer tool."""

    model_config = {"extra": "forbid"}

    id: str = Field(..., description="Tool slug, e.g. 'uv'")
    display_name: str = Field(..., description="Human-readable name, e.g. 'Astral uv'")
    executable_candidates: list[str] = Field(
        ..., description="List of binary names to search on system PATH in priority order"
    )
    version_args: list[str] = Field(
        default_factory=lambda: ["--version"],
        description="CLI flags to elicit version output",
    )
    version_regex: str = Field(
        default=r"(\d+\.\d+(?:\.\d+)?)",
        description="Regular expression to extract version number",
    )
    auth_args: list[str] | None = Field(
        default=None,
        description="CLI command flags to test authentication status",
    )
    operational_args: list[str] | None = Field(
        default=None,
        description="CLI command flags to test daemon/operational status",
    )
    install_guide_url: str = Field(
        default="",
        description="URL with installation instructions",
    )
    suggested_install_command: str = Field(
        default="",
        description="Suggested command to install tool",
    )
    is_core: bool = Field(
        default=False,
        description="Whether tool absence triggers CRITICAL health score",
    )


class ToolDetectionResult(BaseModel):
    """Detailed diagnostic outcome for a single tool."""

    model_config = {"extra": "forbid"}

    tool_id: str
    display_name: str
    status: ToolStatus
    executable_path: Path | None = None
    detected_version: str | None = None
    authenticated: bool | None = None
    operational: bool = False
    details: str = ""
    error_message: str | None = None
    install_guide_url: str = ""
    suggested_install_command: str = ""


class SystemMetadata(BaseModel):
    """Host environment details."""

    model_config = {"extra": "forbid"}

    os: str
    release: str
    architecture: str
    python_runtime: Path
    python_version: str


class EnvironmentReport(BaseModel):
    """Aggregated health report across all inspected tools."""

    model_config = {"extra": "forbid"}

    system: SystemMetadata
    health_score: HealthScore
    tools: list[ToolDetectionResult]
