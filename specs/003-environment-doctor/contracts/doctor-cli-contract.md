# Interface Contract: `ai doctor` CLI Command

**Component**: `ai_dev_toolkit.cli.doctor`  
**Specification**: SPEC-003  
**Version**: `1.0.0`  

---

## 1. Command Invocation Synopsis

```text
Usage: ai doctor [OPTIONS] [TOOL_NAME]

Arguments:
  [TOOL_NAME]  Optional specific tool to diagnose (e.g. 'uv', 'docker', 'git')

Options:
  --strict     Fail with exit code 3 if any inspected tool is NOT_INSTALLED or INCONCLUSIVE.
  --json       Emit machine-readable JSON representation of EnvironmentReport.
  --help, -h   Show this help message and exit.
```

---

## 2. Exit Code Contract

| Code | Name | Condition |
|:---:|:---|:---|
| `0` | **SUCCESS** | Diagnostic completed cleanly (and in `--strict` mode, all tools are operational/accessible). |
| `1` | **GENERAL_ERROR** | Unhandled internal runtime exception. |
| `2` | **USAGE_ERROR** | Unrecognized tool argument passed (e.g., `ai doctor non-existent`). |
| `3` | **HEALTH_CHECK_WARNING** | Triggered only when `--strict` is enabled and at least one tool has status `NOT_INSTALLED` or `INCONCLUSIVE`. |

---

## 3. JSON Output Schema (`ai doctor --json`)

```json
{
  "system": {
    "os": "Linux",
    "release": "6.6.137+rpt-rpi-2712",
    "architecture": "aarch64",
    "python_runtime": "/home/user/.venv/bin/python",
    "python_version": "3.12.14"
  },
  "health_score": "healthy",
  "tools": [
    {
      "tool_id": "uv",
      "display_name": "Astral uv",
      "status": "operational",
      "executable_path": "/home/user/.local/bin/uv",
      "detected_version": "0.4.18",
      "authenticated": null,
      "operational": true,
      "details": "uv is operational and accessible",
      "error_message": null,
      "install_guide_url": "https://docs.astral.sh/uv/",
      "suggested_install_command": "curl -LsSf https://astral.sh/uv/install.sh | sh"
    }
  ]
}
```

---

## 4. Human Terminal Presentation

When executed without `--json`, the CLI renders:
1. **System Banner**: OS name, release, architecture, and Python runtime path.
2. **Tools Status Table**:
   - Columns: `Tool`, `Status`, `Version`, `Executable Path`, `Details / Remediation`
   - Colored status pills:
     - `OPERATIONAL` / `AUTHENTICATED`: Bold Green
     - `ACCESSIBLE`: Green
     - `INSTALLED`: Yellow
     - `NOT_INSTALLED`: Dim Red
     - `INCONCLUSIVE`: Bold Red
3. **Health Summary**: Overall health score (`HEALTHY`, `WARNING`, `CRITICAL`) with remediation suggestions for missing tools.

