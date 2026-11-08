"""Configuration loader and serializer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import platformdirs
import yaml
from pydantic import ValidationError

from ai_dev_toolkit.config.errors import ConfigValidationError
from ai_dev_toolkit.config.models import ToolkitConfig

APP_NAME = "ai-dev-toolkit"


def get_global_config_path() -> Path:
    """Returns platform-standard configuration file path."""
    config_dir = Path(platformdirs.user_config_dir(APP_NAME))
    return config_dir / "config.yaml"


def load_config(config_path: Path | None = None) -> ToolkitConfig:
    """Loads and validates configuration from the specified path or platform default.

    Returns default ToolkitConfig() if the file does not exist.
    Raises ConfigValidationError on syntax or schema errors.
    """
    resolved_path = config_path if config_path is not None else get_global_config_path()

    if not resolved_path.is_file():
        return ToolkitConfig()

    try:
        content = resolved_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigValidationError(
            f"Failed to read configuration file '{resolved_path}': {exc}"
        ) from exc

    try:
        raw_data: Any = yaml.safe_load(content)
    except yaml.YAMLError as exc:
        raise ConfigValidationError(
            f"YAML syntax error in configuration file '{resolved_path}': {exc}"
        ) from exc

    if raw_data is None:
        return ToolkitConfig()

    if not isinstance(raw_data, dict):
        raise ConfigValidationError(
            f"Configuration file '{resolved_path}' must be a YAML mapping (dict), "
            f"got {type(raw_data).__name__}"
        )

    try:
        return ToolkitConfig.model_validate(raw_data)
    except ValidationError as exc:
        details = [
            f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}" for err in exc.errors()
        ]
        raise ConfigValidationError(
            f"Validation error in configuration file '{resolved_path}'",
            details=details,
        ) from exc


def save_config(config: ToolkitConfig, target_path: Path | None = None) -> Path:
    """Serializes and writes configuration to disk safely.

    Creates parent directories if necessary.
    """
    resolved_path = target_path if target_path is not None else get_global_config_path()

    resolved_path.parent.mkdir(parents=True, exist_ok=True)

    data = config.model_dump(mode="json")
    yaml_content = yaml.safe_dump(data, sort_keys=False)

    resolved_path.write_text(yaml_content, encoding="utf-8")
    return resolved_path
