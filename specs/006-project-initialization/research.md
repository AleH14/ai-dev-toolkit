# Phase 0 Research: Project Initialization Workflow (SPEC-006)

**Feature**: Project Initialization Workflow (SPEC-006)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. The 11-Step Project Initialization Lifecycle

### Decision
Implement `InitOrchestrator` in `ai_dev_toolkit.init.orchestrator` executing the 11 discrete steps:

1. **Target Directory Validation**: Verify target path exists or can be created; ensure read/write permissions.
2. **Trait Discovery**: Scan directory markers (`pyproject.toml`, `package.json`, `Dockerfile`, `docker-compose.yml`, `.git`) using `TraitDetector`.
3. **Option Resolution**: Combine discovered traits with explicit CLI flags (`--profile`, `--agent`, `--all-agents`) or interactive prompts.
4. **Profile Composition**: Invoke `ProfileRegistry.compose_profiles()` to merge rule sets, tool requirements, and default templates.
5. **Toolchain Diagnostics**: Check required tools with `DetectEngine` to identify missing binaries and generate informational warnings.
6. **Template Resolution**: Query `TemplateEngine` for active blueprints matching the composite profile (`README.md.j2`, `AGENTS.md.j2`, `SPEC.md.j2`, `ARCHITECTURE.md.j2`).
7. **Context Preparation**: Construct `RenderContext` and `AdapterContext` containing project name, profiles, tools, rules, and host system info.
8. **Blueprint Rendering**: Render all resolved blueprints with strict undefined variable checks and calculate SHA-256 hashes.
9. **Agent Adapter Execution**: Invoke `AdapterRegistry.get_adapter()` for all selected agents to generate native instruction artifacts.
10. **File Action Planning**: Compare all planned artifacts against disk. For each file, determine `FileAction`:
    - `CREATED`: File does not exist on disk.
    - `SKIPPED`: File already exists and `--force` is false.
    - `OVERWRITTEN`: File exists, `--force` is true.
    - `BACKED_UP`: Pre-existing file saved to `.bak` prior to overwrite.
11. **Persistence & Manifest Recording**:
    - If `--dry-run`: Skip all disk I/O.
    - If executing: Write approved files, generate `.ai/config.yaml`, write `.ai/sync-manifest.json`, and produce `InitializationReport`.

### Rationale
- Strict separation of planning (in-memory) from execution (disk writes) makes dry-run simulation identical in code path to real execution.
- Enables safe idempotent re-runs: if all files exist and match, 0 files are modified.

---

## 2. Trait Detection Engine

### Decision
Implement `TraitDetector` in `ai_dev_toolkit.init.detector`:
- Inspects target directory for markers:
  - `pyproject.toml`, `uv.lock`, `requirements.txt`, `Pipfile`, `setup.py` → `python`
  - `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock` → `node`
  - `Dockerfile`, `docker-compose.yml`, `compose.yaml` → `docker`
  - `main.tf`, `*.tf` → `cloud`
- In addition, detects whether repository is a git repo (`.git` exists).
- Returns list of `DiscoveredTrait` records.

### Rationale
- Zero-IO scanning of file names provides instant stack inference without parsing full ASTs or package contents.
- Ensures intelligent defaults when running `ai init` in existing repositories.

---

## 3. Sync Manifest Architecture (`.ai/sync-manifest.json`)

### Decision
Format `.ai/sync-manifest.json` as a versioned Pydantic model:
```json
{
  "manifest_version": "1.0.0",
  "project_name": "sample-project",
  "created_at": "2026-11-07T21:35:00Z",
  "last_synced_at": "2026-11-07T21:35:00Z",
  "active_profiles": ["python", "docker"],
  "active_agents": ["copilot", "claude"],
  "files": {
    "AGENTS.md": {
      "path": "AGENTS.md",
      "sha256": "3a8f...",
      "generator": "template:AGENTS.md.j2"
    },
    ".github/copilot-instructions.md": {
      "path": ".github/copilot-instructions.md",
      "sha256": "4b2e...",
      "generator": "adapter:copilot"
    }
  }
}
```

### Rationale
- Serves as the immutable baseline for 3-way synchronization in `SPEC-007` (`ai sync`).
- Records the precise generator origin (template blueprint vs agent adapter) so updates can target the appropriate upstream source.

---

## 4. Safety, Non-Destructive Principles & Backups

### Decision
- **Default (no `--force`)**: Any pre-existing file on disk is marked `SKIPPED`. The user's existing work is never overwritten.
- **With `--force`**: If an existing file exists and its content differs from the newly generated content:
  - The existing file is copied to `<filename>.bak` (e.g. `README.md.bak`).
  - The new file is written.
  - Both actions (`BACKED_UP` and `OVERWRITTEN`) are recorded in the report.

### Rationale
- Complies strictly with Constitution Principle 7 ("Strict Security & Non-Destructive Defaults").

