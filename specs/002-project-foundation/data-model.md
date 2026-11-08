# Phase 1 Data Model: Project Foundation, Packaging & CLI Core (SPEC-002)

**Feature**: Project Foundation, Packaging & CLI Core (SPEC-002)  
**Date**: 2026-11-07  
**Status**: Ratified / Baseline  

---

## 1. Data Models (`ai_dev_toolkit.config.models`)

### 1.1 `OutputFormat`
```python
from enum import Enum

class OutputFormat(str, Enum):
    RICH = "rich"
    JSON = "json"
    PLAIN = "plain"
```

### 1.2 `UserPreferences`
```python
from pydantic import BaseModel, Field

class UserPreferences(BaseModel):
    model_config = {"extra": "forbid"}

    default_output_format: OutputFormat = Field(
        default=OutputFormat.RICH,
        description="Default terminal output style (rich, json, or plain)",
    )
    auto_backup_on_overwrite: bool = Field(
        default=True,
        description="Whether to automatically create .bak copies before file overwrites",
    )
    check_for_updates: bool = Field(
        default=True,
        description="Check for upstream toolkit updates during CLI runs",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging verbosity (DEBUG, INFO, WARNING, ERROR)",
    )
```

### 1.3 `ToolkitConfig`
```python
from pathlib import Path
from pydantic import BaseModel, Field

class ToolkitConfig(BaseModel):
    model_config = {"extra": "forbid"}

    schema_version: str = Field(
        default="1.0.0",
        description="Configuration schema version",
    )
    preferences: UserPreferences = Field(
        default_factory=UserPreferences,
        description="User customization options",
    )
    default_agents: list[str] = Field(
        default_factory=lambda: ["codex", "copilot", "claude"],
        description="List of AI coding agents targeted by default during project initialization",
    )
    default_profiles: list[str] = Field(
        default_factory=lambda: ["python"],
        description="List of technology profiles applied by default",
    )
    custom_template_dirs: list[Path] = Field(
        default_factory=list,
        description="Custom directories searched for user template overrides",
    )
```

### 1.4 `CLIState` (In-Memory Runtime Context)
```python
from dataclasses import dataclass
from pathlib import Path

@dataclass
class CLIState:
    is_json: bool = False
    is_quiet: bool = False
    is_verbose: bool = False
    config_override_path: Path | None = None
```

---

## 2. Default Configuration Template (`config.default.yaml`)

```yaml
# AI Dev Toolkit Default Configuration
schema_version: "1.0.0"

preferences:
  default_output_format: "rich"
  auto_backup_on_overwrite: true
  check_for_updates: true
  log_level: "INFO"

default_agents:
  - "codex"
  - "copilot"
  - "claude"

default_profiles:
  - "python"

custom_template_dirs: []
```

---

## 3. Validation Invariants & Error Rules

1. **Strict Key Enforcement**: Any unknown key in `config.yaml` immediately fails validation with `extra_forbidden` error, preventing unnoticed typos (e.g. `loglevel` instead of `log_level`).
2. **Schema Versioning**: `schema_version` must be a valid semver string matching `^\d+\.\d+\.\d+$`.
3. **Immutability of Defaults**: When no user configuration file exists, the system provides an immutable default instance of `ToolkitConfig` without writing files unless explicitly initiated by the user.

