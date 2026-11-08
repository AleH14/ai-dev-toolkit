# Tasks: Synchronization, Drift Detection & Safe Updates (`ai sync`)

**Input**: Design documents from `/specs/007-synchronization-engine/`

**Prerequisites**: [`plan.md`](plan.md) (required), [`spec.md`](spec.md) (required for user stories), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)

**Tests**: Test-driven development tasks are included for each user story and contract per Constitution Principle 8.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Exact file paths are specified in all descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish domain models, status enums, and exception types for project synchronization and drift detection.

- [X] T001 [P] Create DriftStatus enum, SyncAction enum, SyncStrategy enum, SyncFileResult, SyncOptions, and SyncReport models (with model_config extra='forbid') in src/ai_dev_toolkit/sync/models.py
- [X] T002 [P] Define SyncError exception and package exports in src/ai_dev_toolkit/sync/__init__.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core 3-way drift analysis engine, baseline manifest loader, and manifest updater.

**⚠️ CRITICAL**: 3-way analysis engine and manifest updater block user story execution and CLI commands.

- [X] T003 Implement SyncEngine 3-way analysis logic (loading .ai/config.yaml, loading .ai/sync-manifest.json, hashing local disk files, rendering upstream canonical templates/adapters, and classifying drift status) in src/ai_dev_toolkit/sync/engine.py
- [X] T004 Implement manifest update logic in SyncEngine updating last_synced_at and fresh SHA-256 hashes in .ai/sync-manifest.json in src/ai_dev_toolkit/sync/engine.py

**Checkpoint**: Foundation ready - user story implementation and testing can now proceed.

---

## Phase 3: User Story 1 - Deterministic 3-Way Synchronization & Drift Detection (Priority: P1) 🎯 MVP

**Goal**: Deliver deterministic 3-way synchronization updating clean, non-conflicting files on disk, refreshing sync manifests, and supporting dry-run and JSON outputs.

**Independent Test**: Execute `ai sync` in a repository with updated upstream templates; verify clean files are updated, manifest is refreshed, and `--dry-run` performs 0 disk writes.

### Tests for User Story 1 ⚠️

- [X] T005 [P] [US1] Unit and contract tests for SyncEngine clean in-sync detection, upstream update application, --dry-run simulation, and --json serialization in tests/test_sync.py

### Implementation for User Story 1

- [X] T006 [US1] Implement non-conflicting upstream update file writes and dry-run execution path in src/ai_dev_toolkit/sync/engine.py
- [X] T007 [US1] Wire CLI ai sync command options (--dry-run, --json, [path]) and Rich table rendering in src/ai_dev_toolkit/cli/sync.py
- [X] T008 [US1] Verify automated synchronization and idempotency against quickstart.md Scenarios 2.1 and 3.2

**Checkpoint**: User Story 1 complete and independently testable (MVP Milestone).

---

## Phase 4: User Story 2 - Non-Destructive Conflict Detection & Safe Resolution (Priority: P2)

**Goal**: Protect developer customizations by detecting 3-way conflicts, generating `.incoming` side-by-side files, and supporting `.bak` backups with `--force`.

**Independent Test**: Modify a local tracked file, trigger upstream drift, execute `ai sync`; verify local file is preserved and `.incoming` candidate file is written.

### Tests for User Story 2 ⚠️

- [X] T009 [P] [US2] Unit and contract tests for conflict detection, .incoming side-by-side generation, .bak backup generation on --force, and --strategy in tests/test_sync.py

### Implementation for User Story 2

- [X] T010 [US2] Implement conflict resolution strategies (incoming, backup, keep) and side-by-side writing in src/ai_dev_toolkit/sync/engine.py
- [X] T011 [US2] Implement --force and --strategy CLI options and conflict warning notices in src/ai_dev_toolkit/cli/sync.py
- [X] T012 [US2] Verify conflict preservation and backup generation against quickstart.md Scenario 2.3

**Checkpoint**: User Story 2 complete and independently testable alongside User Story 1.

---

## Phase 5: User Story 3 - CI Drift Auditing & Verification Mode (`ai sync --check`) (Priority: P3)

**Goal**: Provide non-mutating audit mode (`ai sync --check`) that detects configuration drift and exits with deterministic exit codes for CI pipelines.

**Independent Test**: Run `ai sync --check` on a drifted repo; verify exit code 1 with drift table output, and exit code 0 when repository is clean.

### Tests for User Story 3 ⚠️

- [X] T013 [P] [US3] Unit and contract tests for --check verification mode, exit codes (0 for clean, 1 for drift, 2 for uninitialized), and uninitialized repo handling in tests/test_sync.py

### Implementation for User Story 3

- [X] T014 [US3] Implement check-only mode and uninitialized repo detection in src/ai_dev_toolkit/sync/engine.py
- [X] T015 [US3] Wire --check option and deterministic exit code handling (0 vs 1 vs 2) in src/ai_dev_toolkit/cli/sync.py
- [X] T016 [US3] Verify CI check mode against quickstart.md Scenario 3.1

**Checkpoint**: All 3 user stories complete, integrated, and verified.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Quality hardening, strict typing, linting, and test coverage validation across the synchronization subsystem.

- [X] T017 [P] Run static type checking with uv run mypy src tests and resolve any strict typing issues
- [X] T018 [P] Run code formatting and linting with uv run ruff check src tests and uv run ruff format src tests
- [X] T019 Execute complete test suite with coverage report uv run pytest --cov=src to verify >= 90% coverage
- [X] T020 Validate end-to-end user workflows against specs/007-synchronization-engine/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 models - blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Phase 2 - MVP Milestone
- **User Story 2 (Phase 4)**: Depends on Phase 2 and US1 sync engine core
- **User Story 3 (Phase 5)**: Depends on Phase 2 and US1 CLI routing
- **Polish (Phase 6)**: Depends on completion of all user stories

### User Story Dependencies

- **User Story 1 (P1)**: Independent of US2 and US3. Core 3-way synchronization and dry-run preview.
- **User Story 2 (P2)**: Builds upon 3-way reconciler to handle conflict branches (`incoming`, `backup`, `keep`).
- **User Story 3 (P3)**: Builds upon drift analysis to provide non-zero exit codes in `--check` mode.

---

## Parallel Execution Opportunities

- **Phase 1 Models**: T001 (`models.py`) and T002 (`__init__.py`) can be written in parallel.
- **Phase 4 & 5 Tests**: T009 (conflict tests) and T013 (check mode tests) can run in parallel.
- **Phase 6 Polish**: T017 (`mypy`) and T018 (`ruff`) can be executed concurrently.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Models setup (T001, T002)
2. Complete Phase 2: Foundational engine & manifest updater (T003, T004)
3. Complete Phase 3: Non-conflicting synchronization, dry-run, and CLI (T005 - T008)
4. **STOP and VALIDATE**: Test User Story 1 independently via `pytest tests/test_sync.py -k "sync or dry_run"`

### Incremental Delivery

1. Phase 1 + Phase 2 → Core 3-way drift engine operational
2. Phase 3 (US1) → Clean file synchronization and manifest updating (MVP)
3. Phase 4 (US2) → Non-destructive conflict handling (`.incoming` and `.bak`)
4. Phase 5 (US3) → CI check mode (`--check`) with deterministic exit codes
5. Phase 6 → 100% test pass rate, 0 lint errors, 0 mypy errors, >= 90% coverage

