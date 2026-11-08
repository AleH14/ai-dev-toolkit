# Tasks: AI Agent Integration Adapters

**Input**: Design documents from `/specs/005-agent-adapters/`

**Prerequisites**: [`plan.md`](plan.md) (required), [`spec.md`](spec.md) (required for user stories), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)

**Tests**: Test-driven development tasks are included for each user story and contract per Constitution Principle 8.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Exact file paths are specified in all descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish base data models and the abstract adapter interface for all AI coding agents.

- [X] T001 [P] Create AgentOutputArtifact (with SHA-256 content hashing), AdapterContext, and AgentDefinition models (with model_config extra='forbid') in src/ai_dev_toolkit/adapters/models.py
- [X] T002 [P] Create BaseAgentAdapter abstract base class with id, display_name, description, config_file_path, autonomous, target_files, and generate(context) in src/ai_dev_toolkit/adapters/base.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core adapter registry, exception hierarchy, and standard agent definitions.

**⚠️ CRITICAL**: Foundational adapter registry and definitions block user story integration and CLI listing.

- [X] T003 Implement AdapterRegistry with registration, lookup, validation, and detect_path_conflicts in src/ai_dev_toolkit/adapters/registry.py
- [X] T004 Define exceptions AdapterError, AdapterNotFoundError, and AdapterPathConflictError in src/ai_dev_toolkit/adapters/registry.py and export in src/ai_dev_toolkit/adapters/__init__.py
- [X] T005 Update STANDARD_AGENTS in src/ai_dev_toolkit/adapters/definitions.py to include all 5 agents (copilot, claude, codex, antigravity, devin)

**Checkpoint**: Foundation ready - user story implementation and testing can now proceed.

---

## Phase 3: User Story 1 - Core Coding Assistant Adapters (Copilot, Claude Code, Codex) (Priority: P1) 🎯 MVP

**Goal**: Deliver dedicated translation adapters for GitHub Copilot, Claude Code, and OpenAI Codex that convert canonical rules and active profiles into native instruction files.

**Independent Test**: Programmatically generate configurations for Copilot, Claude Code, and Codex; verify `.github/copilot-instructions.md`, `CLAUDE.md`, and `.codex/instructions.md` are accurately generated with correct domain sections, command recipes, and zero raw template tags.

### Tests for User Story 1 ⚠️

- [X] T006 [P] [US1] Unit and contract tests for CopilotAdapter, ClaudeAdapter, and CodexAdapter generation in tests/test_adapters.py

### Implementation for User Story 1

- [X] T007 [P] [US1] Implement CopilotAdapter emitting .github/copilot-instructions.md with structured domain rules and path guidance in src/ai_dev_toolkit/adapters/copilot.py
- [X] T008 [P] [US1] Implement ClaudeAdapter emitting CLAUDE.md with concise command recipes and behavioral boundaries in src/ai_dev_toolkit/adapters/claude.py
- [X] T009 [P] [US1] Implement CodexAdapter emitting .codex/instructions.md with system guidance and runtime tool expectations in src/ai_dev_toolkit/adapters/codex.py
- [X] T010 [US1] Verify hermetic generation of core coding assistants against quickstart.md Scenario 2.1

**Checkpoint**: User Story 1 complete and independently testable (MVP Milestone).

---

## Phase 4: User Story 2 - Autonomous Coding Agent Adapters (Antigravity & Devin) (Priority: P2)

**Goal**: Deliver dedicated translation adapters for autonomous agents (Google Antigravity and Cognition Devin) translating rules, tool definitions, and procedural workflows into structured agent files.

**Independent Test**: Generate configurations using AntigravityAdapter and DevinAdapter; verify that Antigravity rules are partitioned into `.agent/rules/*.md` and Devin instructions contain setup steps and architectural constraints.

### Tests for User Story 2 ⚠️

- [X] T011 [P] [US2] Unit and contract tests for AntigravityAdapter and DevinAdapter generation in tests/test_adapters.py

### Implementation for User Story 2

- [X] T012 [P] [US2] Implement AntigravityAdapter emitting AGENTS.md and .agent/rules/*.md partitioned domain rules in src/ai_dev_toolkit/adapters/antigravity.py
- [X] T013 [P] [US2] Implement DevinAdapter emitting .devin/instructions.md with environment setup, playbook commands, and boundaries in src/ai_dev_toolkit/adapters/devin.py
- [X] T014 [US2] Verify autonomous agent generation and prominent safety constraints against quickstart.md Scenario 2.2

**Checkpoint**: User Story 2 complete and independently testable alongside User Story 1.

---

## Phase 5: User Story 3 - Adapter Registry, Validation & Collision Detection (Priority: P3)

**Goal**: Wire all 5 adapters into AdapterRegistry with path conflict detection and integrate with the CLI `ai list agents` command.

**Independent Test**: Query AdapterRegistry for all 5 adapters, run path conflict validation, and verify CLI table/JSON output against schemas.

### Tests for User Story 3 ⚠️

- [X] T015 [P] [US3] Unit and contract tests for AdapterRegistry discovery, ID validation, and path conflict detection in tests/test_adapters.py

### Implementation for User Story 3

- [X] T016 [US3] Wire all 5 adapter classes into AdapterRegistry default initialization in src/ai_dev_toolkit/adapters/registry.py
- [X] T017 [US3] Update ai list agents command in src/ai_dev_toolkit/cli/list_cmd.py to display all 5 agents with Rich table and --json outputs
- [X] T018 [US3] Verify registry conflict detection and CLI listing against quickstart.md Scenarios 2.3 and 3

**Checkpoint**: All 5 adapters discoverable, validated, and collision-free.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Quality hardening, strict typing, linting, and test coverage validation across all adapters.

- [X] T019 [P] Run static type checking with uv run mypy src tests and resolve any strict typing issues
- [X] T020 [P] Run code formatting and linting with uv run ruff check src tests and uv run ruff format src tests
- [X] T021 Execute complete test suite with coverage report uv run pytest --cov=src to verify >= 90% coverage
- [X] T022 Validate end-to-end user workflows against specs/005-agent-adapters/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 models - blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Phase 2 - MVP Milestone
- **User Story 2 (Phase 4)**: Depends on Phase 2 - can proceed in parallel with US1 or sequentially
- **User Story 3 (Phase 5)**: Depends on Phase 2, US1, and US2 adapters
- **Polish (Phase 6)**: Depends on completion of all user stories

### User Story Dependencies

- **User Story 1 (P1)**: Independent of US2 and US3. Implements Copilot, Claude, and Codex adapters.
- **User Story 2 (P2)**: Independent of US1; implements Antigravity and Devin adapters.
- **User Story 3 (P3)**: Integrates all 5 adapters into registry lookup and CLI presentation.

---

## Parallel Execution Opportunities

- **Phase 1 Models**: T001 (`models.py`) and T002 (`base.py`) can be authored concurrently.
- **Phase 3 Adapters**: T007 (`copilot.py`), T008 (`claude.py`), and T009 (`codex.py`) can be authored in parallel.
- **Phase 4 Adapters**: T012 (`antigravity.py`) and T013 (`devin.py`) can be authored in parallel.
- **Phase 6 Polish**: T019 (`mypy`) and T020 (`ruff`) can be executed concurrently.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Models and base interface (T001, T002)
2. Complete Phase 2: Adapter registry and definitions (T003 - T005)
3. Complete Phase 3: Core assistant adapters (T006 - T010)
4. **STOP and VALIDATE**: Test User Story 1 independently via `pytest tests/test_adapters.py -k "copilot or claude or codex"`

### Incremental Delivery

1. Phase 1 + Phase 2 → Adapter architecture operational
2. Phase 3 (US1) → Copilot, Claude, and Codex native instructions validated (MVP)
3. Phase 4 (US2) → Antigravity and Devin autonomous adapters validated
4. Phase 5 (US3) → Full registry discovery, conflict detection, and `ai list agents` validated
5. Phase 6 → 100% test pass rate, 0 lint errors, 0 mypy errors, >= 90% coverage

