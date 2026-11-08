"""Data models for AI coding agent adapters."""

from pathlib import Path

from pydantic import BaseModel


class AgentDefinition(BaseModel):
    """Metadata for supported AI coding agents."""

    model_config = {"extra": "forbid"}

    id: str
    display_name: str
    config_file_path: Path
    description: str

