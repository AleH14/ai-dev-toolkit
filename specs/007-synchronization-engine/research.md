# Phase 0 Research: Synchronization, Drift Detection & Safe Updates (`ai sync`)

**Feature**: SPEC-007 Synchronization Engine  
**Date**: 2026-11-07  
**Status**: Completed  

---

## 1. 3-Way Drift Analysis & Reconciler Architecture

### Decision
Implement a deterministic 3-way comparison algorithm in `src/ai_dev_toolkit/sync/engine.py` that evaluates three distinct states for every tracked artifact:
1. **Base**: The state recorded in `.ai/sync-manifest.json` at the time of project initialization or the last synchronization (`sha256` recorded in `ManifestFileRecord`).
2. **Local**: The current physical file on disk in the target repository (`target_dir / path`).
3. **Upstream**: The artifact freshly generated in-memory by synthesizing the repository's active profiles (from `.ai/config.yaml`), canonical blueprints (`TemplateEngine`), and agent adapters (`AdapterRegistry`).

### 3-Way State Truth Table

| Local == Base | Upstream == Base | Drift Classification | Action (`--strategy=incoming`) | Action (`--force`) |
|:---:|:---:|:---|:---|:---|
| **True** | **True** | `UNCHANGED` | `SKIPPED` (No mutation) | `SKIPPED` |
| **True** | **False** | `UPSTREAM_UPDATE` | `SYNCED` (Write upstream, update manifest) | `SYNCED` |
| **False** | **True** | `LOCAL_MODIFIED` | `PRESERVED` (Keep local edit, retain base) | `PRESERVED` |
| **False** | **False** | `CONFLICT` (diverged) | `CONFLICT_INCOMING` (Write `<path>.incoming`) | `CONFLICT_BACKUP` (Write `<path>.bak`, overwrite `<path>`) |
| **Missing** | N/A | `MISSING_LOCAL` | `RECREATED` (Write upstream) | `RECREATED` |

### Rationale
- **Zero Accidental Clobbering**: Developer customizations (where `Local != Base`) are never overwritten silently.
- **Selective Updating**: Upstream improvements (new rules, security guidelines, refined agent instructions) flow smoothly into projects where the developer hasn't modified those specific files.
- **Side-by-Side Ingestion**: When conflicts occur, developers can immediately inspect `<path>.incoming` to review upstream recommendations without loss of context.

### Alternatives Rejected
- **2-Way Merge (Disk vs Upstream)**: Cannot distinguish between user local edits and upstream updates; would clobber user changes on update or fail to apply upstream changes if diff-based.
- **Git Merge Drivers (`git merge-file`)**: AI instruction files are markdown-based and often structural; automated text line-merging often corrupts prompt directives and schema headers.

---

## 2. Configuration & Manifest Discovery Lifecycle

### Decision
`SyncEngine` executes the following sequence:
1. **Locate Target**: Resolves `target_dir` (defaulting to current working directory).
2. **Verify Initialization**: Checks for the existence of `.ai/config.yaml` and `.ai/sync-manifest.json`. If either is missing, raise `SyncError("Repository is not initialized. Run 'ai init' first.", exit_code=2)`.
3. **Parse Project Config**: Loads project name, active profiles, and active agents from `.ai/config.yaml`.
4. **Parse Manifest**: Loads the baseline `SyncManifest` containing recorded SHA-256 hashes and generators.
5. **Render Upstream Artifacts**:
   - Calls `ProfileRegistry.compose_profiles(config.profiles)` and resolves canonical rules.
   - Renders blueprint templates with `RenderContext`.
   - Invokes `AdapterRegistry.get_adapter(aid).generate(adapter_ctx)` for each active agent.
6. **Evaluate Drift**: Computes current local disk SHA-256 digests and classifies each file according to the 3-way truth table.
7. **Execute Reconciler**: Writes files (or skips if `dry_run` or `check_only`), generates backups or `.incoming` files, and updates the manifest.

### Rationale
Reusing the domain models established in SPEC-004, SPEC-005, and SPEC-006 (`SyncManifest`, `ManifestFileRecord`, `AdapterContext`, `RenderContext`) guarantees 100% schema consistency across the entire toolkit.

---

## 3. Safe Conflict Resolution Strategies

### Decision
Support three configurable conflict strategies via CLI option `--strategy`:
1. `incoming` (**Default**): Preserves the local modified file at `<path>` and saves the upstream version at `<path>.incoming`. Manifest keeps the original base hash to prompt eventual resolution.
2. `backup` (also triggered via `--force` / `-f`): Creates `<path>.bak` containing the local content, overwrites `<path>` with upstream, and updates the manifest.
3. `keep`: Ignores upstream changes, preserves local content, and updates the manifest's base hash to the current local hash to acknowledge the customization.

### Rationale
Provides flexibility for both interactive developer workflows and automated scripting while maintaining strict adherence to Constitution Principle 5 (Non-Destructive Templating).

---

## 4. CI Audit & Exit Code Standard

### Decision
Standardize CLI exit codes for `ai sync`:
- `0`: Success (all files synchronized or clean; in `--check` mode, 0 drift detected).
- `1`: Drift detected (in `--check` mode when files require updates or are diverged) or general runtime error.
- `2`: Configuration / Uninitialized error (missing `.ai/` directory, invalid options, or corrupted manifest).

### Rationale
Ensures standard Unix convention for linters and audit tools (0 = clean, 1 = drift/warning, 2 = usage error). Enables easy integration in GitHub Actions, GitLab CI, and pre-commit hooks.

