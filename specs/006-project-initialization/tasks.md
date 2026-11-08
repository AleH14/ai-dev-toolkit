# Tasks: Project Initialization Workflow

**Input**: Design documents from `/specs/006-project-initialization/`

**Prerequisites**: [`plan.md`](plan.md) (required), [`spec.md`](spec.md) (required for user stories), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)

**Tests**: Test-driven development tasks are included for each user story and contract per Constitution Principle 8.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Exact file paths are specified in all descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish domain models, manifest schemas, and exception types for project initialization.

- [X] T001 [P] Create FileAction enum, FileOperation, DiscoveredTrait, ManifestFileRecord, SyncManifest, InitOptions, and InitializationReport models (with model_config extra='forbid') in src/ai_dev_toolkit/init/models.py
- [X] T002 [P] Define InitError exception and package exports in src/ai_dev_toolkit/init/__init__.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core stack trait detector, initialization orchestrator, and manifest persistence engine.

**⚠️ CRITICAL**: Trait detector and orchestration engine block user story execution and CLI commands.

- [X] T003 Implement TraitDetector inspecting marker files (pyproject.toml, package.json, Dockerfile, docker-compose.yml, main.tf, .git) in src/ai_dev_toolkit/init/detector.py
- [X] T004 Implement InitOrchestrator 11-step lifecycle engine (directory validation, profile resolution, blueprint rendering, adapter execution, and operation planning) in src/ai_dev_toolkit/init/orchestrator.py
- [X] T005 Implement manifest writing (.ai/sync-manifest.json) and project config writing (.ai/config.yaml) in src/ai_dev_toolkit/init/orchestrator.py

**Checkpoint**: Foundation ready - user story implementation and testing can now proceed.

---

## Phase 3: User Story 1 - Automated & Non-Interactive Repository Bootstrapping (Priority: P1) 🎯 MVP

**Goal**: Deliver deterministic, non-interactive project bootstrapping synthesizing profiles, blueprints, agent adapters, and sync manifests with non-destructive file preservation.

**Independent Test**: Execute `ai init --profile python --profile docker --agent copilot --agent claude` on a temporary directory; verify created files, non-destructive skipping on re-runs, and `.bak` backups when `--force` is used.

### Tests for User Story 1 ⚠️

- [X] T006 [P] [US1] Unit and contract tests for InitOrchestrator non-interactive bootstrapping, file writing, config writing, and sync manifest generation in tests/test_init.py

### Implementation for User Story 1

- [X] T007 [US1] Implement non-destructive file writing and forced overwrite backup creation (.bak) in src/ai_dev_toolkit/init/orchestrator.py
- [X] T008 [US1] Implement CLI options (--profile, --agent, --all-agents, --name, --force, [path]) in src/ai_dev_toolkit/cli/init.py
- [X] T009 [US1] Verify automated initialization and idempotency against quickstart.md Scenarios 2.1 and 2.3

**Checkpoint**: User Story 1 complete and independently testable (MVP Milestone).

---

## Phase 4: User Story 2 - Dry-Run Simulation & Manifest Preview (Priority: P2)

**Goal**: Deliver in-memory simulation mode (`ai init --dry-run`) providing planned operation tables and machine-readable JSON reports without modifying the filesystem.

**Independent Test**: Execute `ai init --dry-run` and `ai init --dry-run --json`; verify 0 bytes written to disk and schema-compliant JSON report output.

### Tests for User Story 2 ⚠️

- [X] T010 [P] [US2] Unit and contract tests for dry-run simulation and --json serialization in tests/test_init.py

### Implementation for User Story 2

- [X] T011 [US2] Implement dry-run execution path skipping disk I/O in src/ai_dev_toolkit/init/orchestrator.py
- [X] T012 [US2] Implement --json serialization of InitializationReport in src/ai_dev_toolkit/cli/init.py
- [X] T013 [US2] Verify dry-run execution against quickstart.md Scenarios 2.2 and 3.2

**Checkpoint**: User Story 2 complete and independently testable alongside User Story 1.

---

## Phase 5: User Story 3 - Trait Discovery & Interactive Wizard (Priority: P3)

**Goal**: Automatically detect technology stack traits when flags are omitted and present a formatted Rich summary report with next steps.

**Independent Test**: Run `ai init` in a directory containing `pyproject.toml`; verify `python` profile is automatically inferred and suggested.

### Tests for User Story 3 ⚠️

- [X] T014 [P] [US3] Unit and contract tests for TraitDetector and CLI interactive prompts in tests/test_init.py

### Implementation for User Story 3

- [X] T015 [US3] Integrate TraitDetector into InitOrchestrator to recommend profiles when no CLI flags are supplied in src/ai_dev_toolkit/init/orchestrator.py
- [X] T016 [US3] Implement Rich table summary presentation and interactive prompt fallbacks in src/ai_dev_toolkit/cli/init.py
- [X] T017 [US3] Verify trait detection and CLI table formatting against quickstart.md Scenario 3.1

**Checkpoint**: All 3 user stories complete, integrated, and verified.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Quality hardening, strict typing, linting, and test coverage validation across the initialization subsystem.

- [X] T018 [P] Run static type checking with uv run mypy src tests and resolve any strict typing issues
- [X] T019 [P] Run code formatting and linting with uv run ruff check src tests and uv run ruff format src tests
- [X] T020 Execute complete test suite with coverage report uv run pytest --cov=src to verify >= 90% coverage
- [X] T021 Validate end-to-end user workflows against specs/006-project-initialization/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 models - blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Phase 2 - MVP Milestone
- **User Story 2 (Phase 4)**: Depends on Phase 2 and US1 orchestrator core
- **User Story 3 (Phase 5)**: Depends on Phase 2 trait detector and US1 CLI routing
- **Polish (Phase 6)**: Depends on completion of all user stories

### User Story Dependencies

- **User Story 1 (P1)**: Independent of US2 and US3. Core bootstrapping functionality.
- **User Story 2 (P2)**: Builds upon orchestrator logic to bypass disk writes in dry-run mode.
- **User Story 3 (P3)**: Injects trait detection when CLI options are omitted.

---

## Parallel Execution Opportunities

- **Phase 1 Models**: T001 (`models.py`) and T002 (`__init__.py`) can be written in parallel.
- **Phase 2 Components**: T003 (`detector.py`) and T004 (`orchestrator.py`) can be developed concurrently.
- **Phase 4 & 5 Tests**: T010 (dry-run tests) and T014 (trait detector tests) can run in parallel.
- **Phase 6 Polish**: T018 (`mypy`) and T019 (`ruff`) can be executed concurrently.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Models setup (T001, T002)
2. Complete Phase 2: Foundational detector & orchestrator (T003 - T005)
3. Complete Phase 3: Non-interactive bootstrapping & safety (T006 - T009)
4. **STOP and VALIDATE**: Test User Story 1 independently via `pytest tests/test_init.py -k "bootstrap or non_destructive"`

### Incremental Delivery

1. Phase 1 + Phase 2 → Core initialization engine operational
2. Phase 3 (US1) → Non-interactive bootstrapping, file generation, and manifests (MVP)
3. Phase 4 (US2) → Dry-run mode and JSON reporting
4. Phase 5 (US3) → Trait discovery and Rich summary reporting
5. Phase 6 → 100% test pass rate, 0 lint errors, 0 mypy errors, >= 90% coverage

