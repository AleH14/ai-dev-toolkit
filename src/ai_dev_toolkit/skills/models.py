"""Data models for procedural agent skills."""

from pydantic import BaseModel, Field


class SkillDefinition(BaseModel):
    """Metadata for reusable procedural agent skills."""

    model_config = {"extra": "forbid"}

    id: str
    display_name: str
    description: str
    supported_agents: list[str] = Field(default_factory=list)
    instructions: str = Field(
        default="", description="Markdown procedure body rendered into agent skill files"
    )
