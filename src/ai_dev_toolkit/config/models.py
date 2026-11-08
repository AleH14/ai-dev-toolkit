"""Configuration models for AI Dev Toolkit."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class OutputFormat(StrEnum):
    """Terminal output formatting styles."""

    RICH = "rich"
    JSON = "json"
    PLAIN = "plain"


class UserPreferences(BaseModel):
    """User-specific customization preferences."""

    model_config = {"extra": "forbid"}

    default_output_format: OutputFormat = Field(
        default=OutputFormat.RICH,
        description="Default terminal output style (rich, json, or plain)",
    )
    auto_backup_on_overwrite: bool = Field(
        default=True,
        description="Whether to automatically create .bak copies before file overwrites",
    )
    check_for_updates: bool = Field(
        default=True,
        description="Check for upstream toolkit updates during CLI runs",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging verbosity (DEBUG, INFO, WARNING, ERROR)",
    )


class ToolkitConfig(BaseModel):
    """Root configuration data model for AI Dev Toolkit."""

    model_config = {"extra": "forbid"}

    schema_version: str = Field(
        default="1.0.0",
        pattern=r"^\d+\.\d+\.\d+$",
        description="Configuration schema semver version",
    )
    preferences: UserPreferences = Field(
        default_factory=UserPreferences,
        description="User customization options",
    )
    default_agents: list[str] = Field(
        default_factory=lambda: ["codex", "copilot", "claude"],
        description="List of AI coding agents targeted by default",
    )
    default_profiles: list[str] = Field(
        default_factory=lambda: ["python"],
        description="List of technology profiles applied by default",
    )
    custom_template_dirs: list[Path] = Field(
        default_factory=list,
        description="Custom directories searched for user template overrides",
    )
