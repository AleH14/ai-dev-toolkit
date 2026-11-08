# Interface Contract: CLI (`ai`)

**Component**: `ai_dev_toolkit.cli`  
**Standard**: Command-Line Interface Protocol  
**Version**: `1.0.0`  

---

## 1. Global Command Options & Exit Codes

### Global Flags
- `--help`, `-h`: Show help message and exit (`0`).
- `--version`, `-V`: Output toolkit version string and exit (`0`).
- `--json`: Output machine-readable JSON payload to `stdout` (`0` or `1`).
- `--quiet`, `-q`: Suppress informational messages; output errors only.
- `--verbose`, `-v`: Enable debug-level diagnostic output.
- `--non-interactive`, `--yes`, `-y`: Auto-confirm destructive or modifying actions.

### Standardized Exit Codes
- `0`: **SUCCESS** — Command executed completely and cleanly.
- `1`: **GENERAL_ERROR** — Unhandled operational exception, filesystem failure, or runtime issue.
- `2`: **USAGE_ERROR** — Invalid arguments, unknown flag, or schema validation error.
- `3`: **HEALTH_CHECK_WARNING** — Tooling diagnostic identified missing or broken dependencies.
- `4`: **SYNC_CONFLICT** — Unresolved file merge conflict encountered during non-interactive sync.
- `130`: **CANCELLED** — User interrupted command via SIGINT / Ctrl+C.

---

## 2. Command Specifications

### 2.1 `ai doctor`
Evaluates system environment, developer toolchains, runtimes, and agent readiness.

```text
Usage: ai doctor [OPTIONS] [TOOL_NAME]

Arguments:
  [TOOL_NAME]  Optional specific tool to diagnose (e.g. 'uv', 'docker')

Options:
  --strict     Fail with exit code 3 if any tool is NOT_INSTALLED or INCONCLUSIVE
  --json       Emit machine-readable JSON array of ToolDetectionResult
```

**JSON Output Schema**:
```json
{
  "system": {
    "os": "Linux",
    "release": "6.6.137+rpt-rpi-2712",
    "architecture": "aarch64",
    "python_runtime": "/usr/bin/python3",
    "python_version": "3.11.2"
  },
  "overall_status": "HEALTHY",
  "tools": [
    {
      "tool_id": "uv",
      "status": "OPERATIONAL",
      "executable_path": "/home/user/.local/bin/uv",
      "detected_version": "0.4.18",
      "authenticated": null,
      "operational": true,
      "details": "uv is operational and accessible",
      "error_message": null
    }
  ]
}
```

### 2.2 `ai init`
Bootstraps a repository with canonical rules, documentation templates, and agent configurations.

```text
Usage: ai init [OPTIONS] [TARGET_DIR]

Arguments:
  [TARGET_DIR]  Target repository root (defaults to current working directory)

Options:
  --profile, -p   Technology profile(s) to apply (e.g. -p python -p docker)
  --agent, -a     AI Agent adapter(s) to target (e.g. -a copilot -a claude)
  --force, -f     Overwrite existing files (creates timestamped .bak backups)
  --dry-run       Preview file generation and changes without modifying disk
  --json          Emit machine-readable InitializationReport
```

### 2.3 `ai sync`
Reconciles canonical upstream templates and rules with the local repository.

```text
Usage: ai sync [OPTIONS] [TARGET_DIR]

Arguments:
  [TARGET_DIR]  Target repository root (defaults to '.')

Options:
  --dry-run       List proposed changes and conflicts without writing to disk
  --check         Exit with code 4 if drift or unmerged changes are detected
  --json          Emit machine-readable SyncReport
```

### 2.4 `ai list`
Lists registered technology profiles, canonical rules, installed skills, and supported agents.

```text
Usage: ai list [OPTIONS] {profiles|rules|skills|agents}

Options:
  --json          Output structured JSON list
```

