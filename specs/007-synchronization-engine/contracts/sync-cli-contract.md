# Interface Contract: `ai sync` CLI Command

**Component**: `ai_dev_toolkit.cli.sync`  
**Specification**: SPEC-007  
**Version**: `1.0.0`  

---

## 1. Command Invocation Synopsis

```text
Usage: ai sync [OPTIONS] [PATH]

Arguments:
  [PATH]  Target project directory to synchronize. [default: .]

Options:
  --dry-run              List proposed updates and conflicts without modifying disk.
  --check                Audit repository for drift; exit code 0 if clean, 1 if drifted.
  --force, -f            Overwrite conflicting files (creates .bak copies).
  --strategy             Conflict resolution strategy: incoming, backup, keep [default: incoming].
  --json                 Emit machine-readable JSON SyncReport.
  --help, -h             Show this help message and exit.
```

---

## 2. CLI JSON Output Schema (`ai sync --json`)

```json
{
  "project_name": "sample-service",
  "target_dir": "/path/to/sample-service",
  "dry_run": false,
  "check_only": false,
  "is_in_sync": true,
  "files": [
    {
      "path": "README.md",
      "status": "unchanged",
      "action": "skipped",
      "base_hash": "a1b2c3d4...",
      "local_hash": "a1b2c3d4...",
      "upstream_hash": "a1b2c3d4...",
      "detail": "File matches upstream standards"
    },
    {
      "path": ".github/copilot-instructions.md",
      "status": "upstream_update",
      "action": "synced",
      "base_hash": "11111111...",
      "local_hash": "11111111...",
      "upstream_hash": "22222222...",
      "detail": "Updated from upstream copilot adapter"
    }
  ],
  "synced_count": 1,
  "skipped_count": 1,
  "conflict_count": 0,
  "preserved_count": 0,
  "recreated_count": 0,
  "manifest_updated": true
}
```

---

## 3. Exit Code Contract

| Exit Code | Condition |
|:---|:---|
| **0** | Repository successfully synchronized, or `--check` verified 0 drift. |
| **1** | `--check` detected configuration drift or conflicts; or filesystem permission error. |
| **2** | Target repository is uninitialized (missing `.ai/`) or command usage error. |

