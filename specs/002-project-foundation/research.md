# Phase 0 Research: Project Foundation, Packaging & CLI Core (SPEC-002)

**Feature**: Project Foundation, Packaging & CLI Core (SPEC-002)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. Build System & Packaging Standard

### Decision
Use `hatchling` as the build backend in `pyproject.toml` with `uv` managing the virtual environment and package installation:
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "ai-dev-toolkit"
version = "0.1.0"
description = "A cross-platform personal development infrastructure for AI coding agents."
readme = "README.md"
requires-python = ">=3.11"
license = { text = "MIT" }
authors = [{ name = "AI Dev Toolkit Maintainers" }]
dependencies = [
    "typer>=0.12.0",
    "pydantic>=2.7.0",
    "pyyaml>=6.0.1",
    "jinja2>=3.1.4",
    "platformdirs>=4.2.0",
    "rich>=13.7.1",
]

[project.scripts]
ai = "ai_dev_toolkit.cli.main:app"

[dependency-groups]
dev = [
    "pytest>=8.2.0",
    "pytest-cov>=5.0.0",
    "ruff>=0.4.0",
    "mypy>=1.10.0",
]
```

### Rationale
- `hatchling` is the default, standard PEP 621 build backend recommended by Astral for `uv`. It provides seamless `src/` layout discovery without extraneous configuration.
- Dependencies match the ratified Constitution and Master System Specification.
- `[project.scripts]` exposes `ai` as the system-wide command entry point when installed.

### Alternatives Considered
- `setuptools`: Heavier footprint, legacy baggage, and slower build times compared to `hatchling`.
- `flit_core`: Good for simple flat packages, but less flexible with `src/` layout configuration.

---

## 2. Typer CLI Architecture & Global Flags

### Decision
Structure the CLI using a top-level `typer.Typer` application in `ai_dev_toolkit.cli.main` with sub-command routers:
```python
import sys
import typer
from rich.console import Console
from ai_dev_toolkit import __version__
from ai_dev_toolkit.cli import doctor, init, sync, list_cmd

app = typer.Typer(
    name="ai",
    help="AI Dev Toolkit: Cross-platform personal development infrastructure for AI coding agents.",
    no_args_is_help=True,
    add_completion=False,
)

# Attach sub-command modules
app.add_typer(doctor.app, name="doctor")
app.add_typer(init.app, name="init")
app.add_typer(sync.app, name="sync")
app.add_typer(list_cmd.app, name="list")
```

Global flags (`--version`, `--json`, `--quiet`, `--verbose`) will be handled via a root callback:
- `--version` / `-V`: Prints package version and exits (`raise typer.Exit(code=0)`).
- `--json`: Sets an in-memory state flag in `cli_state.is_json = True`, causing handlers to format payloads with `json.dumps()` to `sys.stdout` and suppress decorative Rich console prints.
- Unhandled exceptions are caught by a custom exception hook, redacting secrets, formatting an actionable error, and returning exit code `1`.

### Rationale
- Modular: Each command lives in its own submodule (`cli/doctor.py`, `cli/init.py`), keeping code organized and preventing circular dependencies.
- Zero boilerplate: `Typer` automatically handles `--help` screens and argument parsing.
- Deterministic output: Separating Rich terminal output from `--json` stream ensures scriptability for downstream tools and agents.

---

## 3. Configuration Directory Resolution & Safe Loading

### Decision
Locate configuration directories cross-platform using `platformdirs.user_config_dir("ai-dev-toolkit")`:
- Linux: `~/.config/ai-dev-toolkit/config.yaml`
- macOS: `~/Library/Application Support/ai-dev-toolkit/config.yaml`
- Windows: `%APPDATA%\ai-dev-toolkit\config.yaml`

Loading logic (`ai_dev_toolkit.config.loader`):
1. Check if `<user_config_dir>/config.yaml` exists.
2. If missing: Return in-memory default `ToolkitConfig()` without requiring disk writes (read-only safe).
3. If present: Read with `yaml.safe_load()`.
4. Validate with `ToolkitConfig.model_validate(raw_dict)`.
5. If validation fails: Raise `ConfigValidationError` containing field names and line numbers, formatted clearly for the user without stack traces.

### Rationale
- Completely eliminates platform path discrepancies (`\` vs. `/`).
- Respects OS conventions and read-only environments.
- Strict Pydantic v2 validation prevents silent typos in user configuration.

---

## 4. Test Harness Design

### Decision
Use `pytest` combined with `typer.testing.CliRunner`:
- `CliRunner(mix_stderr=False)` allows isolated assertions on `stdout` and `stderr`.
- Hermetic test cases verify:
  1. `ai --version` outputs valid version string and exits with `0`.
  2. `ai --help` outputs all registered commands and exits with `0`.
  3. `ai --invalid` outputs usage error and exits with `2`.
  4. `ai doctor --help`, `ai init --help`, `ai sync --help`, `ai list --help` display accurate sub-command help screens.
  5. Configuration loader returns valid defaults and raises validation errors on bad YAML.
- No network access or disk mutations outside `tmp_path` fixtures.

