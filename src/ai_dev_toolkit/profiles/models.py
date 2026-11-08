"""Data models for composable technology profiles."""

from pydantic import BaseModel, Field


class TechnologyProfile(BaseModel):
    """Composable technology stack definition."""

    model_config = {"extra": "forbid"}

    name: str = Field(..., description="Unique profile slug, e.g. 'python'")
    display_name: str
    description: str = ""
    extends: list[str] = Field(default_factory=list, description="Parent profile names inherited")
    included_rules: list[str] = Field(
        default_factory=list, description="Rule IDs bundled by default"
    )
    required_tools: list[str] = Field(
        default_factory=list, description="Tool IDs needed, e.g. ['python', 'uv']"
    )
    default_templates: list[str] = Field(
        default_factory=list, description="Default blueprints rendered"
    )
    suggested_skills: list[str] = Field(
        default_factory=list, description="Recommended procedural workflows"
    )


class CompositeProfile(BaseModel):
    """Resolved combination of multiple technology profiles."""

    model_config = {"extra": "forbid"}

    source_profiles: list[str]
    included_rules: list[str]
    required_tools: list[str]
    default_templates: list[str]
    suggested_skills: list[str]
