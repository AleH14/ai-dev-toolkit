# Quickstart Validation Guide: Project Foundation, Packaging & CLI Core (SPEC-002)

**Feature**: Project Foundation, Packaging & CLI Core (SPEC-002)  
**Date**: 2026-11-07  
**Status**: Ready for Validation  

---

## 1. Setup & Installation Scenarios

### Step 1: Environment Synchronization with `uv`
Ensure package dependencies and virtual environment are cleanly resolved:
```bash
uv sync
```
*Expected*: Installs `typer`, `pydantic`, `pyyaml`, `jinja2`, `platformdirs`, `rich`, and development tools (`pytest`, `ruff`, `mypy`).

---

## 2. CLI Validation Scenarios

### Scenario 2.1: Version Inspection
```bash
uv run ai --version
```
*Expected*: Outputs version string, e.g.:
```text
ai-dev-toolkit version 0.1.0 (Python 3.11.x, Linux aarch64)
```

```bash
uv run ai --version --json
```
*Expected*: Returns JSON with `exit_code: 0`:
```json
{
  "name": "ai-dev-toolkit",
  "version": "0.1.0",
  "python_version": "3.11.2",
  "platform": "Linux",
  "architecture": "aarch64"
}
```

### Scenario 2.2: Root Help Screen
```bash
uv run ai --help
```
*Expected*: Displays command description and list of sub-commands (`doctor`, `init`, `sync`, `list`).

### Scenario 2.3: Sub-command Help Screens
```bash
uv run ai doctor --help
uv run ai init --help
uv run ai sync --help
uv run ai list --help
```
*Expected*: Displays sub-command specific arguments and options per CLI contract.

### Scenario 2.4: Unknown Flag Handling
```bash
uv run ai --non-existent-flag
```
*Expected*: Fails with exit code `2` (Usage Error) and displays actionable error message.

---

## 3. Configuration Validation Scenarios

### Scenario 3.1: Python API Schema Verification
```bash
uv run python -c "
from ai_dev_toolkit.config.loader import load_config
cfg = load_config()
print('Default agents:', cfg.default_agents)
assert 'codex' in cfg.default_agents
print('Config load OK')
"
```
*Expected*: Prints default agents and completes with exit code `0`.

### Scenario 3.2: Malformed YAML Rejection
Verify that bad YAML raises a structured validation error without crashing:
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.config.loader import load_config
from ai_dev_toolkit.config.errors import ConfigValidationError

with tempfile.NamedTemporaryFile(suffix='.yaml', mode='w', delete=False) as f:
    f.write('preferences:\n  unknown_field: true\n')
    path = Path(f.name)

try:
    load_config(path)
    print('Failed: should have raised')
except ConfigValidationError as e:
    print('Passed: caught ConfigValidationError:', e)
finally:
    path.unlink()
"
```
*Expected*: Catches `ConfigValidationError` indicating `unknown_field` is forbidden.

---

## 4. Test Suite Execution

Run the complete test suite:
```bash
uv run pytest
```
*Expected*: 100% of unit and CLI contract tests pass.

