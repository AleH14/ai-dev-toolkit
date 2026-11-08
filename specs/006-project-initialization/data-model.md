# Phase 1 Data Model: Project Initialization Workflow (SPEC-006)

**Feature**: Project Initialization Workflow (SPEC-006)  
**Date**: 2026-11-07  
**Status**: Ratified / Baseline  

---

## 1. Domain Entities & Models (`ai_dev_toolkit.init.models`)

### 1.1 `FileAction` & `FileOperation`

Represents the planned and executed filesystem mutation for an artifact.

```python
from enum import StrEnum
from pathlib import Path
from pydantic import BaseModel, Field

class FileAction(StrEnum):
    """Action taken on a target file during initialization."""

    CREATED = "created"
    SKIPPED = "skipped"
    OVERWRITTEN = "overwritten"
    BACKED_UP = "backed_up"

class FileOperation(BaseModel):
    """Record of a planned or executed file operation."""

    model_config = {"extra": "forbid"}

    path: Path = Field(..., description="Destination path relative to project root")
    action: FileAction
    generator: str = Field(..., description="Source origin, e.g. 'template:README.md.j2' or 'adapter:copilot'")
    content_hash: str = Field(..., description="SHA-256 hash of generated content")
    detail: str = Field(default="", description="Explanatory message, e.g. 'File already exists, preserved'")
```

### 1.2 `DiscoveredTrait`

Stack markers detected in the target workspace.

```python
class DiscoveredTrait(BaseModel):
    """Technology evidence discovered in target directory."""

    model_config = {"extra": "forbid"}

    marker_file: str = Field(..., description="File name detected, e.g. 'pyproject.toml'")
    recommended_profile: str = Field(..., description="Inferred profile slug, e.g. 'python'")
    description: str = ""
```

### 1.3 `SyncManifest` & `ManifestFileRecord`

Structure of `.ai/sync-manifest.json` recording baseline state for 3-way synchronization.

```python
class ManifestFileRecord(BaseModel):
    """File entry in sync manifest."""

    model_config = {"extra": "forbid"}

    path: str
    sha256: str
    generator: str

class SyncManifest(BaseModel):
    """State tracking manifest saved at .ai/sync-manifest.json."""

    model_config = {"extra": "forbid"}

    manifest_version: str = "1.0.0"
    project_name: str
    created_at: str
    last_synced_at: str
    active_profiles: list[str]
    active_agents: list[str]
    files: dict[str, ManifestFileRecord]
```

### 1.4 `InitOptions` & `InitializationReport`

CLI input options and comprehensive output report.

```python
class InitOptions(BaseModel):
    """Input options controlling project initialization."""

    model_config = {"extra": "forbid"}

    target_dir: Path = Path(".")
    project_name: str | None = None
    profiles: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    all_agents: bool = False
    dry_run: bool = False
    force: bool = False

class InitializationReport(BaseModel):
    """Summary report produced after project initialization."""

    model_config = {"extra": "forbid"}

    project_name: str
    target_dir: Path
    dry_run: bool
    profiles: list[str]
    agents: list[str]
    operations: list[FileOperation]
    created_count: int
    skipped_count: int
    backed_up_count: int
    manifest_path: Path | None = None
    config_path: Path | None = None
```

