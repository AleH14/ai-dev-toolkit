"""Tests for configuration models, directory resolution, and YAML loading."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from ai_dev_toolkit.config.errors import ConfigValidationError
from ai_dev_toolkit.config.loader import (
    get_global_config_path,
    load_config,
    save_config,
)
from ai_dev_toolkit.config.models import OutputFormat, ToolkitConfig, UserPreferences


def test_default_config_instantiation() -> None:
    """Verify that ToolkitConfig has valid default attributes without any file."""
    config = ToolkitConfig()
    assert config.schema_version == "1.0.0"
    assert config.preferences.default_output_format == OutputFormat.RICH
    assert config.preferences.auto_backup_on_overwrite is True
    assert "codex" in config.default_agents
    assert "copilot" in config.default_agents
    assert "claude" in config.default_agents
    assert "python" in config.default_profiles
    assert config.custom_template_dirs == []


def test_config_strict_validation_forbids_extra_fields() -> None:
    """Verify that unknown fields trigger Pydantic validation error."""
    with pytest.raises(ValidationError):
        ToolkitConfig(unexpected_key="invalid")  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        UserPreferences(unknown_pref=True)  # type: ignore[call-arg]


def test_global_config_path_resolution() -> None:
    """Verify that get_global_config_path returns a path ending with config.yaml."""
    path = get_global_config_path()
    assert isinstance(path, Path)
    assert path.name == "config.yaml"
    assert "ai-dev-toolkit" in str(path)


def test_load_config_non_existent_file_returns_defaults(tmp_path: Path) -> None:
    """Verify that loading from a non-existent file path falls back cleanly to defaults."""
    missing_file = tmp_path / "does_not_exist.yaml"
    config = load_config(missing_file)
    assert isinstance(config, ToolkitConfig)
    assert config.schema_version == "1.0.0"


def test_save_and_load_config(tmp_path: Path) -> None:
    """Verify round-trip serialization and deserialization of configuration."""
    target_path = tmp_path / "sub" / "config.yaml"
    config = ToolkitConfig(
        default_agents=["copilot", "claude"],
        default_profiles=["python", "docker"],
        preferences=UserPreferences(
            default_output_format=OutputFormat.JSON,
            log_level="DEBUG",
        ),
    )

    saved_path = save_config(config, target_path)
    assert saved_path == target_path
    assert saved_path.is_file()

    loaded = load_config(target_path)
    assert loaded.default_agents == ["copilot", "claude"]
    assert loaded.default_profiles == ["python", "docker"]
    assert loaded.preferences.default_output_format == OutputFormat.JSON
    assert loaded.preferences.log_level == "DEBUG"


def test_load_config_malformed_yaml_raises_error(tmp_path: Path) -> None:
    """Verify that syntax errors in YAML raise ConfigValidationError."""
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text("preferences: [unclosed list", encoding="utf-8")

    with pytest.raises(ConfigValidationError) as excinfo:
        load_config(bad_yaml)
    assert "YAML syntax error" in str(excinfo.value)


def test_load_config_invalid_schema_raises_error(tmp_path: Path) -> None:
    """Verify that unknown keys in YAML raise ConfigValidationError with field details."""
    invalid_yaml = tmp_path / "invalid.yaml"
    invalid_yaml.write_text("unknown_setting: 123\n", encoding="utf-8")

    with pytest.raises(ConfigValidationError) as excinfo:
        load_config(invalid_yaml)
    assert "Validation error" in str(excinfo.value)
