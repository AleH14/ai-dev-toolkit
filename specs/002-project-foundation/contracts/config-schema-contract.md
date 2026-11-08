# Interface Contract: Configuration Schema & Loader

**Component**: `ai_dev_toolkit.config`  
**Specification**: SPEC-002  
**Version**: `1.0.0`  

---

## 1. File Format & Discovery

Configuration files are serialized in YAML format. The system searches the following paths in order:

1. **Explicit path**: Passed programmatically or via environment variable `AI_CONFIG_PATH`.
2. **Project-level config**: `<project_root>/.ai/config.yaml`.
3. **User global config**: `<user_config_dir>/ai-dev-toolkit/config.yaml` resolved via `platformdirs.user_config_dir("ai-dev-toolkit")`.
4. **Built-in default**: Returned in-memory if no configuration file exists on disk.

---

## 2. YAML Schema Definition

```yaml
# Strict Schema (Unknown keys forbidden)
schema_version: string (required, semver, e.g. "1.0.0")

preferences:
  default_output_format: string (enum: "rich", "json", "plain", default: "rich")
  auto_backup_on_overwrite: boolean (default: true)
  check_for_updates: boolean (default: true)
  log_level: string (enum: "DEBUG", "INFO", "WARNING", "ERROR", default: "INFO")

default_agents:
  - string (e.g. "codex", "copilot", "claude")

default_profiles:
  - string (e.g. "python", "node", "docker")

custom_template_dirs:
  - string (filepath to custom templates)
```

---

## 3. Loader API Protocol

```python
from pathlib import Path
from ai_dev_toolkit.config.models import ToolkitConfig

def get_global_config_path() -> Path:
    """Returns platform-standard configuration file path."""
    ...

def load_config(config_path: Path | None = None) -> ToolkitConfig:
    """
    Loads and validates configuration from the specified path or platform default.
    Returns default ToolkitConfig() if file does not exist.
    Raises ConfigValidationError if YAML is invalid or schema fails validation.
    """
    ...

def save_config(config: ToolkitConfig, target_path: Path | None = None) -> Path:
    """
    Serializes and writes configuration to disk safely.
    Creates parent directories if necessary.
    """
    ...
```

