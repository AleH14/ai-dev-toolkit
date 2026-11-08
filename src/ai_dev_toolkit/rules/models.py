"""Data models for canonical engineering rules."""

from enum import StrEnum

from pydantic import BaseModel, Field


class RuleDomain(StrEnum):
    """The 8 canonical engineering rule domains."""

    CORE = "core"
    STANDARDS = "standards"
    GIT = "git"
    SECURITY = "security"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    COMMUNICATION = "communication"
    AGENT_BEHAVIOR = "agent_behavior"


class Rule(BaseModel):
    """A canonical, declarative engineering directive."""

    model_config = {"extra": "forbid"}

    id: str = Field(..., description="Unique slug ID, e.g. 'git/conventional-commits'")
    domain: RuleDomain
    title: str
    content: str
    tags: list[str] = Field(default_factory=list)
    version: str = "1.0.0"
    mandatory: bool = True

