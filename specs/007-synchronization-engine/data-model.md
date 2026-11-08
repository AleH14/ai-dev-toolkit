# Phase 1 Data Model: Synchronization & Drift Detection (SPEC-007)

**Feature**: Synchronization, Drift Detection & Safe Updates (`ai sync`)  
**Date**: 2026-11-07  
**Status**: Ratified / Baseline  

---

## 1. Domain Entities & Models (`ai_dev_toolkit.sync.models`)

### 1.1 `DriftStatus` & `SyncAction`

```python
from enum import StrEnum
from pathlib import Path
from pydantic import BaseModel, Field


class DriftStatus(StrEnum):
    """3-way comparison classification of a repository artifact."""

    UNCHANGED = "unchanged"              # Local == Base == Upstream
    UPSTREAM_UPDATE = "upstream_update"  # Local == Base, Upstream != Base
    LOCAL_MODIFIED = "local_modified"    # Local != Base, Upstream == Base
    CONFLICT = "conflict"                # Local != Base, Upstream != Base
    MISSING_LOCAL = "missing_local"      # File in Base manifest missing from disk


class SyncAction(StrEnum):
    """Action executed or planned for an artifact during synchronization."""

    SKIPPED = "skipped"                  # Unchanged or preserved
    SYNCED = "synced"                    # Written from upstream
    PRESERVED = "preserved"              # Kept local version intact
    CONFLICT_INCOMING = "incoming_file"  # Saved to <path>.incoming
    CONFLICT_BACKUP = "backed_up"        # Saved to <path>.bak, overwritten
    RECREATED = "recreated"              # Recreated missing local file


class SyncStrategy(StrEnum):
    """Strategy for resolving conflicts between local edits and upstream updates."""

    INCOMING = "incoming"  # Preserve local, write <path>.incoming
    BACKUP = "backup"      # Backup local to <path>.bak, overwrite <path>
    KEEP = "keep"          # Preserve local, update manifest to local hash
```

---

### 1.2 `SyncFileResult`

Record representing comparison and resolution for a single tracked artifact.

```python
class SyncFileResult(BaseModel):
    """Record of a single file's drift status and synchronization action."""

    model_config = {"extra": "forbid"}

    path: Path = Field(..., description="Project-relative path to the file")
    status: DriftStatus = Field(..., description="Drift classification")
    action: SyncAction = Field(..., description="Action taken or planned")
    base_hash: str | None = Field(default=None, description="SHA-256 hash from manifest")
    local_hash: str | None = Field(default=None, description="Current SHA-256 hash on disk")
    upstream_hash: str = Field(..., description="Freshly rendered upstream SHA-256 hash")
    detail: str = Field(default="", description="Human-readable explanation")
```

---

### 1.3 `SyncOptions` & `SyncReport`

CLI input options and comprehensive synchronization report.

```python
class SyncOptions(BaseModel):
    """Input parameters controlling synchronization execution."""

    model_config = {"extra": "forbid"}

    target_dir: Path = Path(".")
    dry_run: bool = False
    check_only: bool = False
    force: bool = False
    strategy: SyncStrategy = SyncStrategy.INCOMING


class SyncReport(BaseModel):
    """Comprehensive summary of repository synchronization results."""

    model_config = {"extra": "forbid"}

    project_name: str
    target_dir: Path
    dry_run: bool
    check_only: bool
    is_in_sync: bool
    files: list[SyncFileResult]
    synced_count: int
    skipped_count: int
    conflict_count: int
    preserved_count: int
    recreated_count: int
    manifest_updated: bool
```

---

### 1.4 `SyncError`

```python
class SyncError(Exception):
    """Base exception for synchronization errors."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code
```

