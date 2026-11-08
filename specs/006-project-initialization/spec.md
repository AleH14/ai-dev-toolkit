# Feature Specification: Project Initialization Workflow (`ai init`)

**Feature Branch**: `006-project-initialization`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "Project Initialization Workflow (SPEC-006)"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Sections 4.9, 8.2)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md) (Principles 1, 2, 3, 5, 6, 7, 8, 10)  
**Preceding Features**: [`SPEC-002`](../002-project-foundation), [`SPEC-003`](../003-environment-doctor), [`SPEC-004`](../004-rules-templates-profiles), [`SPEC-005`](../005-agent-adapters)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Automated & Non-Interactive Repository Bootstrapping (Priority: P1) 🎯 MVP

As a developer or automated script bootstrapping a new or existing repository, I need a deterministic CLI command (`ai init`) that composes technology profiles, renders documentation blueprints, invokes agent adapters, and records synchronization metadata into `.ai/sync-manifest.json` without requiring interactive input, so that my repository is immediately standardized for AI coding agents.

**Why this priority**: Serves as the primary entry point for using the toolkit in real repositories and CI/CD pipelines. Automates the synthesis of all prior milestones (rules, profiles, blueprints, and agent adapters).

**Independent Test**: Execute `ai init --profile python --profile docker --agent copilot --agent claude` on a temporary directory; verify that documentation blueprints (`README.md`, `AGENTS.md`, `SPEC.md`, `ARCHITECTURE.md`), agent instructions (`.github/copilot-instructions.md`, `CLAUDE.md`), project configuration (`.ai/config.yaml`), and sync manifest (`.ai/sync-manifest.json`) are generated cleanly without errors.

**Acceptance Scenarios**:

1. **Given** target directory and specified profiles (`python`, `docker`) and agents (`copilot`, `claude`), **When** running `ai init`, **Then** the engine composes profiles, renders blueprints, invokes adapters, and writes all target files alongside `.ai/sync-manifest.json`.
2. **Given** an existing directory with pre-existing files (e.g., existing `README.md`), **When** running `ai init` without `--force`, **Then** the engine preserves existing files without overwriting them and records the skipped state.
3. **Given** `--force` flag, **When** writing a conflicting file, **Then** the engine creates a `.bak` backup copy before writing the new version.
4. **Given** repeated executions on the same directory, **When** re-running `ai init`, **Then** the operation is strictly idempotent, reporting all existing files as unchanged and modifying nothing.

---

### User Story 2 - Dry-Run Simulation & Manifest Preview (Priority: P2)

As a developer evaluating toolkit adoption or running automated pull request checks, I need a dry-run mode (`ai init --dry-run`) that simulates the full initialization lifecycle without writing any files to disk, outputting a detailed change preview or machine-readable JSON report.

**Why this priority**: Enables developers to inspect exactly what files would be created, skipped, or overwritten before permitting any filesystem mutation, ensuring strict compliance with non-destructive principles.

**Independent Test**: Execute `ai init --dry-run` on a sample repository; verify that zero bytes are written to disk, and the command outputs a table or JSON object listing all planned file creations, paths, and calculated SHA-256 hashes.

**Acceptance Scenarios**:

1. **Given** `--dry-run` option, **When** `ai init` is executed, **Then** the engine performs all detection, profile composition, blueprint rendering, and artifact hashing in-memory without creating or modifying any file on disk.
2. **Given** `--dry-run --json`, **When** executed, **Then** the CLI emits a JSON report conforming to the `InitializationReport` schema with planned actions for every file.

---

### User Story 3 - Trait Discovery & Interactive Wizard (Priority: P3)

As a developer running `ai init` in an existing repository without CLI flags, I need automatic technology stack detection (e.g., detecting `pyproject.toml` as Python, `package.json` as Node.js, `Dockerfile` as Docker) with interactive confirmation, so that I can configure my repository quickly with sensible defaults.

**Why this priority**: Maximizes developer ergonomics by eliminating the need to memorize profile and agent names during interactive setup.

**Independent Test**: Run `ai init` in a directory containing `pyproject.toml`; verify that the discovery engine automatically detects and recommends the `python` profile.

**Acceptance Scenarios**:

1. **Given** a directory containing `pyproject.toml` or `uv.lock`, **When** analyzing project traits, **Then** the discovery engine recommends the `python` profile.
2. **Given** a directory containing `package.json`, **When** analyzing project traits, **Then** the discovery engine recommends the `node` profile.
3. **Given** a directory containing `Dockerfile` or `docker-compose.yml`, **When** analyzing project traits, **Then** the discovery engine recommends the `docker` profile.
4. **Given** interactive execution, **When** prompts are answered, **Then** the engine proceeds using confirmed selections and renders an initialization summary report.

---

### Edge Cases

- **Existing Project with Dirty Git Tree**: Does `ai init` require a clean git working tree? The engine warns if uncommitted git changes exist, but proceeds safely using non-destructive file preservation.
- **Unrecognized Profile or Agent**: How does the CLI react if the user requests an invalid profile or agent? The command fails early with exit code 2 and prints available profiles and agents.
- **Write Permission Failure**: What happens if the target directory has read-only permissions? The orchestrator aborts with exit code 1, reporting a clear permission error without leaving partial temporary files.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST implement an initialization orchestrator in `src/ai_dev_toolkit/init/` executing the 11-step project bootstrapping lifecycle.
- **FR-002**: The system MUST support trait discovery inspecting project markers (`pyproject.toml`, `package.json`, `Dockerfile`, `docker-compose.yml`, `.git`) to infer active profiles.
- **FR-003**: The CLI MUST support arguments and options: `path` (default current working directory), `--profile` / `-p` (repeatable), `--agent` / `-a` (repeatable), `--all-agents`, `--dry-run`, `--force`, and `--json`.
- **FR-004**: The engine MUST render canonical documentation blueprints (`README.md`, `AGENTS.md`, `SPEC.md`, `ARCHITECTURE.md`) based on active profiles and project context.
- **FR-005**: The engine MUST invoke all selected agent adapters (`copilot`, `claude`, `codex`, `antigravity`, `devin`) to generate native instruction files.
- **FR-006**: The engine MUST generate `.ai/sync-manifest.json` recording every created file, its generator source, creation timestamp, and SHA-256 hash.
- **FR-007**: The engine MUST generate `.ai/config.yaml` recording project metadata, active profiles, and configured agents.
- **FR-008**: The engine MUST be strictly non-destructive: existing files MUST NOT be overwritten unless `--force` is explicitly provided.
- **FR-009**: When `--force` overwrites an existing file, the engine MUST create a backup file with `.bak` extension.
- **FR-010**: The CLI MUST display an initialization summary table showing created, skipped, and backed-up files alongside next-step recommendations.

### Key Entities

- **`ProjectTrait`**: Discovered technology evidence (file marker, recommended profile).
- **`FileAction`**: Enum representing planned/executed file operation (`CREATED`, `SKIPPED`, `OVERWRITTEN`, `BACKED_UP`).
- **`SyncManifest`**: Model representing `.ai/sync-manifest.json` tracking file paths, SHA-256 hashes, generators, and timestamps.
- **`InitializationReport`**: Summary data model containing project name, target path, active profiles, selected agents, file actions, and health status.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Dry-run initialization executes in under 200 milliseconds; disk initialization executes in under 500 milliseconds.
- **SC-002**: 100% idempotency: Re-running `ai init` on an initialized directory modifies 0 files and reports 100% of existing files as skipped/unchanged.
- **SC-003**: 100% of generated files have verified matching SHA-256 checksums in `.ai/sync-manifest.json`.
- **SC-004**: Zero files clobbered: 0 pre-existing files overwritten when running without `--force`.
- **SC-005**: 100% test coverage across the initialization orchestrator, trait detector, and CLI commands.

---

## Assumptions

- Target paths default to the current working directory if not specified.
- Trait discovery operates locally on existing filesystem markers without network requests.
- All 5 adapters implemented in `SPEC-005` are available for selection during initialization.

