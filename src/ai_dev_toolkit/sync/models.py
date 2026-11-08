"""Data models and schemas for repository synchronization and drift detection."""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field


class SyncError(Exception):
    """Base exception for synchronization errors."""

    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class DriftStatus(StrEnum):
    """3-way comparison classification of a repository artifact."""

    UNCHANGED = "unchanged"
    UPSTREAM_UPDATE = "upstream_update"
    LOCAL_MODIFIED = "local_modified"
    CONFLICT = "conflict"
    MISSING_LOCAL = "missing_local"


class SyncAction(StrEnum):
    """Action executed or planned for an artifact during synchronization."""

    SKIPPED = "skipped"
    SYNCED = "synced"
    PRESERVED = "preserved"
    CONFLICT_INCOMING = "incoming_file"
    CONFLICT_BACKUP = "backed_up"
    RECREATED = "recreated"


class SyncStrategy(StrEnum):
    """Strategy for resolving conflicts between local edits and upstream updates."""

    INCOMING = "incoming"
    BACKUP = "backup"
    KEEP = "keep"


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

