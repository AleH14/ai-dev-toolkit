---
description: "Task list for Environment Discovery & Doctor Subsystem (SPEC-003)"
---

# Tasks: Environment Discovery & Doctor Subsystem (SPEC-003)

**Input**: Design documents from [`specs/003-environment-doctor/`](.)  
**Prerequisites**: [`plan.md`](plan.md), [`spec.md`](spec.md), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)  
**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Detection Infrastructure)

**Purpose**: Establish data models, package layout, and secret sanitization infrastructure

- [X] T001 Initialize package structure in `src/ai_dev_toolkit/detect/`
- [X] T002 [P] Implement `ToolStatus`, `HealthScore`, `ToolDefinition`, `ToolDetectionResult`, `SystemMetadata`, and `EnvironmentReport` models in `src/ai_dev_toolkit/detect/models.py`
- [X] T003 [P] Implement in-memory regex secret sanitizer (`sanitize_diagnostic_text`) in `src/ai_dev_toolkit/detect/sanitizer.py`
- [X] T004 [P] Create unit tests for secret sanitization (GitHub tokens, AWS keys, JWTs, private keys) in `tests/test_sanitizer.py`

---

## Phase 2: Foundational (Process Runner & Tool Definitions)

**Purpose**: Core subprocess runner, tool registry, and detection engine required by all user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Implement safe subprocess execution helper with 5.0s timeout and `shutil.which` in `src/ai_dev_toolkit/detect/runner.py`
- [X] T006 [P] Implement registry of 10 core developer tool definitions (Git, gh, Docker, Docker Compose, Python, Node, npm, uv, AWS CLI, Terraform) in `src/ai_dev_toolkit/detect/definitions.py`
- [X] T007 [P] Implement `DetectEngine` class coordinating tool probing, regex matching, and health score in `src/ai_dev_toolkit/detect/engine.py`
- [X] T008 [P] Create unit tests for `DetectEngine` and mock probe execution in `tests/test_detect_engine.py`
- [X] T009 Export public detect API in `src/ai_dev_toolkit/detect/__init__.py`

**Checkpoint**: Detection engine ready — CLI user story implementation can now begin.

---

## Phase 3: User Story 1 - Full Environment Diagnostics & Health Reporting (Priority: P1) 🎯 MVP

**Goal**: Deliver `ai doctor` full diagnostic scan across all 10 tools with colored status badges, overall health score, and secret sanitization.

**Independent Test**: Run `uv run ai doctor`, verify that all 10 tools are probed, a formatted Rich table is displayed with colored status badges and overall health score, and exits with code `0`.

### Tests for User Story 1 ⚠️
- [X] T010 [P] [US1] Create integration tests for full `ai doctor` command execution and table rendering in `tests/test_doctor_cli.py`

### Implementation for User Story 1
- [X] T011 [US1] Implement full diagnostic scan and Rich terminal table reporting with status badges and health score in `src/ai_dev_toolkit/cli/doctor.py`

**Checkpoint**: At this point, User Story 1 is fully functional and testable as an MVP.

---

## Phase 4: User Story 2 - Targeted Tool Inspection & Machine-Readable Output (Priority: P2)

**Goal**: Support probing a single tool (`ai doctor [TOOL_NAME]`) and emitting machine-readable JSON (`ai doctor --json`).

**Independent Test**: Run `uv run ai doctor python` and `uv run ai doctor --json`, verifying targeted output, valid JSON conforming to `EnvironmentReport`, and exit code `2` for unrecognized tools.

### Tests for User Story 2 ⚠️
- [X] T012 [P] [US2] Create tests for single-tool inspection and `--json` formatting in `tests/test_doctor_cli.py`

### Implementation for User Story 2
- [X] T013 [US2] Implement single-tool filtering and JSON serialization matching `EnvironmentReport` schema in `src/ai_dev_toolkit/cli/doctor.py`
- [X] T014 [US2] Implement unknown tool validation with exit code 2 and helpful suggestions in `src/ai_dev_toolkit/cli/doctor.py`

**Checkpoint**: At this point, User Stories 1 AND 2 work together independently.

---

## Phase 5: User Story 3 - Strict Gate Verification & Remediation Guidance (Priority: P3)

**Goal**: Support `--strict` mode (exits with code `3` if any tool is `NOT_INSTALLED` or `INCONCLUSIVE`) and output actionable installation links.

**Independent Test**: Run `uv run ai doctor --strict` in an environment with missing tools, verifying exit code `3` and presence of installation guide commands.

### Tests for User Story 3 ⚠️
- [X] T015 [P] [US3] Create tests for `--strict` mode (exit code 3) and remediation links in `tests/test_doctor_cli.py`

### Implementation for User Story 3
- [X] T016 [US3] Implement `--strict` exit code 3 enforcement and remediation guide display in `src/ai_dev_toolkit/cli/doctor.py`

**Checkpoint**: All three user stories are now implemented and verified.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Linting, formatting, type checking, and end-to-end validation

- [X] T017 [P] Validate code formatting and linting with `uv run ruff check src tests` and `uv run ruff format --check src tests`
- [X] T018 [P] Validate static typing with `uv run mypy src/ai_dev_toolkit`
- [X] T019 Run full test suite with coverage reporting via `uv run pytest --cov=ai_dev_toolkit`
- [X] T020 Execute manual verification scenarios from `specs/003-environment-doctor/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies
- **Setup (Phase 1)**: Completed.
- **Foundational (Phase 2)**: Completed.
- **User Story 1 (Phase 3)**: Completed.
- **User Story 2 (Phase 4)**: Completed.
- **User Story 3 (Phase 5)**: Completed.
- **Polish (Phase 6)**: Completed.

### Implementation Status
All 20 tasks are completed, tested, and verified with 93% test coverage and zero linting or type errors.
