"""Runtime CLI state and context models."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai_dev_toolkit.config.models import ToolkitConfig


@dataclass
class CLIState:
    """Encapsulates runtime flags and global execution state."""

    is_json: bool = False
    is_quiet: bool = False
    is_verbose: bool = False
    config_override_path: Path | None = None
    config: ToolkitConfig | None = None
