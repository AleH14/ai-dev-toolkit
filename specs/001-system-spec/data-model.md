# Phase 1 Data Model: Master System Specification (SPEC-001)

**Feature**: Master System Specification (SPEC-001)  
**Date**: 2026-11-07  
**Status**: Ratified / Baseline  

---

## 1. Domain Entities & Schemas (Pydantic v2)

All core models inherit from `pydantic.BaseModel` with strict validation enabled (`extra="forbid"`, `frozen=True` where immutable).

### 1.1 Toolkit Configuration (`ai_dev_toolkit.config.models`)

```python
from enum import Enum
from pathlib import Path
from pydantic import BaseModel, Field

class OutputFormat(str, Enum):
    RICH = "rich"
    JSON = "json"
    PLAIN = "plain"

class UserPreferences(BaseModel):
    default_output_format: OutputFormat = OutputFormat.RICH
    auto_backup_on_overwrite: bool = True
    check_for_updates: bool = True
    log_level: str = "INFO"

class ToolkitConfig(BaseModel):
    version: str = Field(..., description="Schema version of configuration")
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    default_agents: list[str] = Field(default_factory=lambda: ["codex", "copilot", "claude"])
    default_profiles: list[str] = Field(default_factory=lambda: ["python"])
    custom_template_dirs: list[Path] = Field(default_factory=list)
```

### 1.2 Rules Entity (`ai_dev_toolkit.rules.models`)

```python
class RuleDomain(str, Enum):
    CORE = "core"
    STANDARDS = "standards"
    GIT = "git"
    SECURITY = "security"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    COMMUNICATION = "communication"
    AGENT_BEHAVIOR = "agent_behavior"

class Rule(BaseModel):
    id: str = Field(..., description="Unique slug ID, e.g. 'git/conventional-commits'")
    domain: RuleDomain
    title: str
    content: str
    tags: list[str] = Field(default_factory=list)
    version: str = "1.0.0"
    mandatory: bool = True
```

### 1.3 Template Entity (`ai_dev_toolkit.templates.models`)

```python
class Template(BaseModel):
    name: str = Field(..., description="Filename identifier, e.g. 'AGENTS.md.j2'")
    target_relative_path: Path = Field(..., description="Project path where rendered, e.g. 'AGENTS.md'")
    content_raw: str
    required_variables: list[str] = Field(default_factory=list)
    description: str = ""
```

### 1.4 Technology Profile (`ai_dev_toolkit.profiles.models`)

```python
class TechnologyProfile(BaseModel):
    name: str = Field(..., description="Profile ID, e.g. 'python'")
    display_name: str
    extends: list[str] = Field(default_factory=list)
    included_rule_ids: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    default_templates: list[str] = Field(default_factory=list)
    suggested_skills: list[str] = Field(default_factory=list)
```

### 1.5 Environment Tool Discovery (`ai_dev_toolkit.detect.models`)

```python
class ToolStatus(str, Enum):
    NOT_INSTALLED = "not_installed"
    INSTALLED = "installed"
    ACCESSIBLE = "accessible"
    AUTHENTICATED = "authenticated"
    OPERATIONAL = "operational"
    INCONCLUSIVE = "inconclusive"

class ToolDefinition(BaseModel):
    id: str = Field(..., description="Tool slug, e.g. 'uv'")
    display_name: str
    executable_candidates: list[str] = Field(..., description="Binary names to search on PATH")
    version_args: list[str] = Field(default_factory=lambda: ["--version"])
    version_regex: str = r"(\d+\.\d+(?:\.\d+)?)"
    auth_command: list[str] | None = None
    verification_command: list[str] | None = None
    install_guide_url: str = ""

class ToolDetectionResult(BaseModel):
    tool_id: str
    status: ToolStatus
    executable_path: Path | None = None
    detected_version: str | None = None
    authenticated: bool | None = None
    operational: bool = False
    details: str = ""
    error_message: str | None = None
```

### 1.6 Synchronization Manifest (`ai_dev_toolkit.sync.models`)

```python
import datetime

class FileOwnership(str, Enum):
    MANAGED = "managed"        # Fully managed by toolkit; safe to update if clean
    USER_CUSTOMIZED = "user"   # User made edits; requires conflict resolution
    READ_ONLY = "read_only"    # Pure upstream file (e.g. frozen vendor skill)

class TrackedFile(BaseModel):
    relative_path: Path
    origin_template: str
    baseline_sha256: str
    last_synced: datetime.datetime
    ownership: FileOwnership = FileOwnership.MANAGED

class SyncManifest(BaseModel):
    schema_version: str = "1.0.0"
    toolkit_version: str
    project_id: str
    created_at: datetime.datetime
    updated_at: datetime.datetime
    selected_profiles: list[str]
    selected_agents: list[str]
    files: list[TrackedFile] = Field(default_factory=list)
```

---

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    ToolkitConfig ||--o{ TechnologyProfile : defaults
    TechnologyProfile ||--o{ Rule : bundles
    TechnologyProfile ||--o{ Template : provisions
    TechnologyProfile ||--o{ ToolDefinition : requires
    
    SyncManifest ||--|{ TrackedFile : records
    TrackedFile }o--|| Template : generated_from
    
    ToolDefinition ||--|| ToolDetectionResult : evaluated_as
```

---

## 3. State Transitions & Validation Rules

### 3.1 ToolStatus State Machine
```mermaid
stateDiagram-v2
    [*] --> ProbePATH
    ProbePATH --> NOT_INSTALLED : Binary not found
    ProbePATH --> INSTALLED : Found on PATH
    INSTALLED --> ACCESSIBLE : Runs version command (rc=0)
    INSTALLED --> INCONCLUSIVE : Version command error / timeout
    ACCESSIBLE --> AUTHENTICATED : Auth command passes (where configured)
    ACCESSIBLE --> OPERATIONAL : No auth command needed & verification passes
    AUTHENTICATED --> OPERATIONAL : Operational verification passes
```

### 3.2 File Synchronization State Transitions
- **Clean Update**: `baseline_sha == local_sha != upstream_sha` -> Replace `local_file`, update `baseline_sha = upstream_sha`.
- **User Modification**: `baseline_sha != local_sha == upstream_sha` -> Retain `local_file`, no change.
- **Merge Conflict**: `baseline_sha != local_sha != upstream_sha` -> Trigger interactive resolution or generate `.bak` / `.new`.

