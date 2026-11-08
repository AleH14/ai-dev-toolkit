# Phase 1 Data Model: Canonical Rules, Profiles & Template Engine (SPEC-004)

**Feature**: Canonical Rules, Profiles & Template Engine (SPEC-004)  
**Date**: 2026-11-07  
**Status**: Ratified / Baseline  

---

## 1. Domain Entities & Models

### 1.1 Rules Domain (`ai_dev_toolkit.rules.models`)

```python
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
```

### 1.2 Technology Profiles Domain (`ai_dev_toolkit.profiles.models`)

```python
class TechnologyProfile(BaseModel):
    """Composable technology stack definition."""

    model_config = {"extra": "forbid"}

    name: str = Field(..., description="Unique profile slug, e.g. 'python'")
    display_name: str
    description: str = ""
    extends: list[str] = Field(default_factory=list, description="Parent profile names inherited")
    included_rules: list[str] = Field(default_factory=list, description="Rule IDs bundled by default")
    required_tools: list[str] = Field(default_factory=list, description="Tool IDs needed, e.g. ['python', 'uv']")
    default_templates: list[str] = Field(default_factory=list, description="Default blueprints rendered")
    suggested_skills: list[str] = Field(default_factory=list, description="Recommended procedural workflows")

class CompositeProfile(BaseModel):
    """Resolved combination of multiple technology profiles."""

    model_config = {"extra": "forbid"}

    source_profiles: list[str]
    included_rules: list[str]
    required_tools: list[str]
    default_templates: list[str]
    suggested_skills: list[str]
```

### 1.3 Templates Domain (`ai_dev_toolkit.templates.models`)

```python
from pathlib import Path

class TemplateDefinition(BaseModel):
    """Metadata describing a blueprint template."""

    name: str = Field(..., description="Template file name, e.g. 'AGENTS.md.j2'")
    target_relative_path: Path = Field(..., description="Default destination file, e.g. 'AGENTS.md'")
    description: str = ""
    required_variables: list[str] = Field(default_factory=list)

class RenderContext(BaseModel):
    """Context variables injected into template rendering."""

    project_name: str
    profiles: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    rules: list[Rule] = Field(default_factory=list)
    extra_vars: dict[str, str] = Field(default_factory=dict)
```

### 1.4 Skills & Agents Definitions (`ai_dev_toolkit.skills.models` & `ai_dev_toolkit.adapters.models`)

```python
class SkillDefinition(BaseModel):
    """Metadata for reusable procedural agent skills."""

    id: str
    display_name: str
    description: str
    supported_agents: list[str] = Field(default_factory=list)

class AgentDefinition(BaseModel):
    """Metadata for supported AI coding agents."""

    id: str
    display_name: str
    config_file_path: Path
    description: str
```

