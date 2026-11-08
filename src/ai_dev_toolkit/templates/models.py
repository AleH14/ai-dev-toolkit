"""Data models for template definitions and rendering context."""

from pathlib import Path

from pydantic import BaseModel, Field

from ai_dev_toolkit.rules.models import Rule


class TemplateDefinition(BaseModel):
    """Metadata describing a blueprint template."""

    model_config = {"extra": "forbid"}

    name: str = Field(..., description="Template file name, e.g. 'AGENTS.md.j2'")
    target_relative_path: Path = Field(
        ..., description="Default destination file, e.g. 'AGENTS.md'"
    )
    description: str = ""
    required_variables: list[str] = Field(default_factory=list)


class RenderContext(BaseModel):
    """Context variables injected into template rendering."""

    model_config = {"extra": "forbid"}

    project_name: str
    profiles: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    rules: list[Rule] = Field(default_factory=list)
    extra_vars: dict[str, str] = Field(default_factory=dict)

