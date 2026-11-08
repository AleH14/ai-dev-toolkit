# Feature Specification: Synchronization, Drift Detection & Safe Updates (`ai sync`)

**Feature Branch**: `007-synchronization-engine`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "SPEC-007: Synchronization, Drift Detection & Safe Updates (ai sync, ai update)"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Sections 4.9, 8.3, 9, 13)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md) (Principles 1, 2, 3, 5, 6, 7, 8, 10)  
**Preceding Features**: [`SPEC-002`](../002-project-foundation), [`SPEC-003`](../003-environment-doctor), [`SPEC-004`](../004-rules-templates-profiles), [`SPEC-005`](../005-agent-adapters), [`SPEC-006`](../006-project-initialization)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Deterministic 3-Way Synchronization & Drift Detection (Priority: P1) 🎯 MVP

As a developer maintaining a repository initialized with `ai init`, I need a command `ai sync` that compares the baseline manifest (`.ai/sync-manifest.json`), local files on disk, and current upstream canonical blueprints and agent adapters, automatically applying non-conflicting updates while detecting user customizations, so that my repository stays aligned with toolkit standards without manual file copying.

**Why this priority**: Solves the central problem of repository divergence and maintenance. Automates non-conflicting rule and template updates across active profiles and agent adapters while honoring developer trust.

**Independent Test**: In an initialized project, modify an upstream template or profile rule; execute `ai sync`; verify that clean, unmodified local files are updated on disk and that `.ai/sync-manifest.json` is updated with fresh SHA-256 digests and timestamps.

**Acceptance Scenarios**:

1. **Given** an initialized repository where local files match the baseline manifest, **When** upstream blueprints or adapters have evolved, **Then** `ai sync` applies the new upstream content to disk and updates `.ai/sync-manifest.json`.
2. **Given** an initialized repository where neither local files nor upstream templates have changed, **When** running `ai sync`, **Then** the command reports zero changes, modifies zero files, and executes idempotently.
3. **Given** `--dry-run` flag, **When** running `ai sync --dry-run`, **Then** the engine simulates the 3-way comparison, reports all planned updates and skips without modifying disk files or the sync manifest.
4. **Given** `--json` flag, **When** running `ai sync --json`, **Then** the command emits a machine-readable `SyncReport` detailing all file actions, hashes, and drift statuses.

---

### User Story 2 - Non-Destructive Conflict Detection & Safe Resolution (Priority: P2)

As a developer who has customized generated rules or agent instruction files, I need `ai sync` to prevent silent overwrites when both my local file and the upstream template have evolved, offering safe conflict preservation strategies (preserving local customization, creating `.incoming` candidate copies, or creating `.bak` backups on `--force`), so that I never lose local modifications.

**Why this priority**: Developer instructions and local customizations are valuable intellectual property. Silent overwriting violates Constitution Principle 5 (Non-Destructive Templating) and destroys developer trust.

**Independent Test**: Modify a local `README.md` or `.github/copilot-instructions.md`; trigger an upstream change; execute `ai sync` without `--force`; verify that the local customization is preserved and a side-by-side `.incoming` file is generated alongside clear console warnings.

**Acceptance Scenarios**:

1. **Given** a file where local SHA-256 differs from baseline AND upstream content differs from baseline (3-way conflict), **When** running `ai sync` without `--force`, **Then** the engine flags the file as `CONFLICT`, preserves the local file intact, and writes the upstream version to `<path>.incoming`.
2. **Given** a 3-way conflict and `--force` flag, **When** running `ai sync --force`, **Then** the engine backs up the existing local file to `<path>.bak` and writes the upstream content to `<path>`.
3. **Given** a 3-way conflict and `--strategy keep`, **When** running `ai sync`, **Then** the engine preserves the local file and records the user customization in the manifest.

---

### User Story 3 - CI Drift Auditing & Verification Mode (`ai sync --check`) (Priority: P3)

As a team lead or CI pipeline operator, I need `ai sync --check` to audit repository configuration against canonical standards and exit with non-zero status code if configuration drift or unmanaged divergence exists, so that CI/CD pipelines can detect and block stale agent instructions or unmanaged divergence.

**Why this priority**: Guarantees organizational compliance and reproducibility across engineering teams without mutating developer workstations or CI environments.

**Independent Test**: Run `ai sync --check` on a repository with modified agent instructions; verify the command exits with exit code 1 and outputs a table of drifted files without mutating any files on disk.

**Acceptance Scenarios**:

1. **Given** a repository where all tracked files match their expected clean state, **When** running `ai sync --check`, **Then** the command exits with code 0 and confirms configuration is synchronized.
2. **Given** a repository where tracked files have drifted from upstream or contain unresolved updates, **When** running `ai sync --check`, **Then** the command exits with code 1 and lists all drifted paths and drift classifications.
3. **Given** an uninitialized directory lacking `.ai/sync-manifest.json` or `.ai/config.yaml`, **When** running `ai sync`, **Then** the command fails early with exit code 2 and prompts the user to initialize the repository first.

---

### Edge Cases

- **Missing Manifest or Config**: Running `ai sync` in a directory without `.ai/sync-manifest.json` or `.ai/config.yaml` exits with code 2 and a helpful error: `"Repository is not initialized. Run 'ai init' first."`
- **Locally Deleted Tracked File**: If a file listed in the manifest was deleted locally by the developer, `ai sync` treats it as missing and recreates it from upstream (or marks it in dry-run/check mode).
- **Corrupted Manifest**: If `.ai/sync-manifest.json` contains malformed JSON or invalid schema, `ai sync` aborts with exit code 2, preserving all project files without mutation.
- **Write Permission Errors**: If disk writes fail due to OS permission constraints, `ai sync` aborts with exit code 1 and leaves the existing manifest intact.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST implement a synchronization engine in `src/ai_dev_toolkit/sync/` executing 3-way synchronization logic comparing Base (manifest), Local (disk), and Upstream (canonical blueprints & adapters).
- **FR-002**: System MUST load configuration from `.ai/config.yaml` and state from `.ai/sync-manifest.json` to identify active profiles, active agents, and recorded SHA-256 hashes.
- **FR-003**: System MUST re-render canonical documentation blueprints and selected agent adapters using the current profile composite and rules registry.
- **FR-004**: System MUST calculate SHA-256 checksums for all local disk files tracked by the sync manifest.
- **FR-005**: System MUST classify each artifact into one of the drift states:
  - `UNCHANGED`: Local matches Base, and Upstream matches Base.
  - `UPSTREAM_UPDATE`: Local matches Base, but Upstream differs (safe to update).
  - `LOCAL_MODIFIED`: Local differs from Base, but Upstream matches Base (user customization preserved).
  - `CONFLICT`: Local differs from Base AND Upstream differs from Base.
  - `MISSING_LOCAL`: Tracked in Base manifest but deleted from disk.
- **FR-006**: System MUST execute non-destructive file updates:
  - Apply `UPSTREAM_UPDATE` files directly to disk.
  - Preserve `LOCAL_MODIFIED` files without modification.
  - Handle `CONFLICT` by writing `<path>.incoming` by default or creating `<path>.bak` if `--force` is enabled.
- **FR-007**: System MUST update `.ai/sync-manifest.json` with new SHA-256 hashes and an updated `last_synced_at` timestamp for all successfully synchronized files.
- **FR-008**: The CLI command `ai sync` MUST support options:
  - `[PATH]`: Target project path (default `.`).
  - `--dry-run`: Preview planned synchronization actions without disk mutation.
  - `--check`: Verification mode; exits with code 0 if in sync, code 1 if drift exists.
  - `--force` / `-f`: Overwrite conflicting local files, creating `.bak` copies.
  - `--strategy`: Conflict strategy (`incoming`, `backup`, `keep`).
  - `--json`: Machine-readable JSON `SyncReport`.
- **FR-009**: The CLI MUST display a Rich summary table displaying file paths, drift statuses, executed actions, and conflict notices.
- **FR-010**: System MUST strictly adhere to non-destructive defaults: zero user files clobbered without explicit user authorization or backup copy creation.

### Key Entities

- **`DriftStatus`**: Enum representing synchronization state (`UNCHANGED`, `UPSTREAM_UPDATE`, `LOCAL_MODIFIED`, `CONFLICT`, `MISSING_LOCAL`).
- **`SyncAction`**: Enum representing action taken (`SYNCED`, `SKIPPED`, `PRESERVED`, `CONFLICT_INCOMING`, `CONFLICT_BACKUP`, `RECREATED`).
- **`SyncFileResult`**: Record representing comparison result and action taken for an individual file.
- **`SyncOptions`**: Input model controlling synchronization behavior (`target_dir`, `dry_run`, `check_only`, `force`, `strategy`).
- **`SyncReport`**: Summary data model containing overall sync status, lists of file actions, counts of updated/conflicted/preserved files, and manifest update timestamps.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 3-way drift analysis executes in under 200 milliseconds for standard repositories with 10+ tracked artifacts.
- **SC-002**: Zero accidental data loss: 100% of user modifications are preserved intact unless `--force` is explicitly provided, with `.bak` copies created for any overwritten files.
- **SC-003**: 100% manifest consistency: All applied updates produce verified matching SHA-256 digests in `.ai/sync-manifest.json`.
- **SC-004**: CI `--check` mode reliably detects any uncommitted upstream or local drift with deterministic exit codes (0 for clean, 1 for drifted).
- **SC-005**: 100% automated test coverage across synchronization models, drift detector, file reconciler, and CLI commands.

---

## Assumptions

- Target project directory must have been previously initialized with `ai init` (possesses `.ai/config.yaml` and `.ai/sync-manifest.json`).
- If `.ai/config.yaml` is present but `.ai/sync-manifest.json` is missing (e.g., gitignored), the engine can reconstruct baseline hashes by treating current upstream templates as baseline.
- Synchronization operates hermetically using local rules, blueprints, and adapters without remote network calls.

