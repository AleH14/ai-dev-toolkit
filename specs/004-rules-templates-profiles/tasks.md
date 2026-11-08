# Tasks: Canonical Rules, Profiles & Template Engine

**Input**: Design documents from `/specs/004-rules-templates-profiles/`

**Prerequisites**: [`plan.md`](plan.md) (required), [`spec.md`](spec.md) (required for user stories), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)

**Tests**: Test-driven development tasks are included for each user story and contract per Constitution Principle 8.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Exact file paths are specified in all descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish domain data models for rules, profiles, templates, skills, and agent definitions.

- [X] T001 [P] Create RuleDomain enum (values: 'core', 'standards', 'git', 'security', 'testing', 'documentation', 'communication', 'agent_behavior') and Rule model (with model_config extra='forbid') in src/ai_dev_toolkit/rules/models.py
- [X] T002 [P] Create TechnologyProfile and CompositeProfile models (with model_config extra='forbid') in src/ai_dev_toolkit/profiles/models.py
- [X] T003 [P] Create TemplateDefinition and RenderContext models (with model_config extra='forbid') in src/ai_dev_toolkit/templates/models.py
- [X] T004 [P] Create SkillDefinition and AgentDefinition metadata models in src/ai_dev_toolkit/skills/models.py and src/ai_dev_toolkit/adapters/models.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core engine registries and infrastructure that MUST be complete before user stories can be fully executed.

**⚠️ CRITICAL**: Foundational engine registries block user story implementation and integration.

- [X] T005 Implement canonical rule definitions across 8 domains (Conventional Commits, TDD, Least Privilege, Cross-Platform hygiene) in src/ai_dev_toolkit/rules/definitions.py
- [X] T006 Implement RulesRegistry indexing, filtering by domain/tag, and rule validation in src/ai_dev_toolkit/rules/registry.py and export in src/ai_dev_toolkit/rules/__init__.py
- [X] T007 Define 5 standard technology profiles ('python', 'node', 'docker', 'cloud', 'ml') with rules, tools, and default templates in src/ai_dev_toolkit/profiles/definitions.py
- [X] T008 Implement ProfileRegistry with DFS cycle detection (raising ProfileCycleError) and composition logic in src/ai_dev_toolkit/profiles/engine.py and export in src/ai_dev_toolkit/profiles/__init__.py
- [X] T009 Implement TemplateEngine with Jinja2 ChoiceLoader, StrictUndefined enforcement, and TemplateError/TemplateNotFoundError in src/ai_dev_toolkit/templates/engine.py and export in src/ai_dev_toolkit/templates/__init__.py

**Checkpoint**: Foundation ready - user story implementation and independent validation can now begin.

---

## Phase 3: User Story 1 - Composable Technology Profiles & Canonical Rules Engine (Priority: P1) 🎯 MVP

**Goal**: Deliver the unified, canonical library of engineering rules across 8 standardized domains and composable technology profiles with cycle detection and deduplication.

**Independent Test**: Programmatically resolve composite profiles (e.g., Python + Docker) and query rules by domain; verify deduplicated rules, tools, and templates with 0 circular dependency errors.

### Tests for User Story 1 ⚠️

- [X] T010 [P] [US1] Unit and contract tests for RulesRegistry domain/tag filtering, retrieval, and validation in tests/test_rules.py
- [X] T011 [P] [US1] Unit and contract tests for ProfileRegistry composition, tool deduplication, and circular dependency detection in tests/test_profiles.py

### Implementation for User Story 1

- [X] T012 [US1] Implement rule collision detection and validation between composed profiles in src/ai_dev_toolkit/profiles/engine.py
- [X] T013 [US1] Verify hermetic profile resolution and rule deduplication against quickstart.md Scenario 3.1

**Checkpoint**: User Story 1 complete and independently testable (MVP Milestone).

---

## Phase 4: User Story 2 - Deterministic Jinja2 Template Rendering & Context Injection (Priority: P2)

**Goal**: Deliver sandboxed Jinja2 template rendering that injects project context into canonical blueprints with strict undefined checking and custom template directory overrides.

**Independent Test**: Render AGENTS.md.j2 and README.md.j2 with project context; verify complete variable interpolation, zero un-rendered Jinja tags, and sub-50ms execution.

### Tests for User Story 2 ⚠️

- [X] T014 [P] [US2] Unit and contract tests for TemplateEngine rendering, strict undefined variable errors, and custom directory overrides in tests/test_templates.py

### Implementation for User Story 2

- [X] T015 [P] [US2] Create canonical blueprints AGENTS.md.j2, SPEC.md.j2, PLAN.md.j2, ARCHITECTURE.md.j2, TASK.md.j2, and README.md.j2 in src/ai_dev_toolkit/templates/blueprints/
- [X] T016 [US2] Implement blueprint listing and custom template override fallback logic in src/ai_dev_toolkit/templates/engine.py
- [X] T017 [US2] Verify template rendering performance (<50ms) and tag hygiene against quickstart.md Scenario 3.2

**Checkpoint**: User Story 2 complete and independently testable alongside User Story 1.

---

## Phase 5: User Story 3 - Resource Discovery & Query CLI (`ai list`) (Priority: P3)

**Goal**: Implement `ai list {profiles|rules|skills|agents}` CLI command with category routing, domain/tag filtering, Rich table formatting, and machine-readable `--json` output.

**Independent Test**: Execute `ai list` for all 4 categories with and without `--json`; verify formatted table output and valid JSON conforming to schemas.

### Tests for User Story 3 ⚠️

- [X] T018 [P] [US3] Unit and CLI contract tests for ai list categories (profiles, rules, skills, agents) with table and --json outputs in tests/test_list_cli.py

### Implementation for User Story 3

- [X] T019 [P] [US3] Define standard skill definitions and agent definitions in src/ai_dev_toolkit/skills/definitions.py and src/ai_dev_toolkit/adapters/definitions.py
- [X] T020 [US3] Implement list command with Rich table views, domain filtering, and JSON formatting in src/ai_dev_toolkit/cli/list_cmd.py
- [X] T021 [US3] Register list command into main Typer CLI app in src/ai_dev_toolkit/cli/main.py
- [X] T022 [US3] Verify CLI listing outputs against quickstart.md Scenarios 2.1, 2.2, and 2.3

**Checkpoint**: All user stories functional, discoverable, and independently testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Quality hardening, strict typing, linting, and test coverage validation across the entire toolkit.

- [X] T023 [P] Run static type checking with uv run mypy src tests and resolve any strict typing issues
- [X] T024 [P] Run code formatting and linting with uv run ruff check src tests and uv run ruff format src tests
- [X] T025 Execute complete test suite with coverage report uv run pytest --cov=src to verify >= 90% coverage
- [X] T026 Validate end-to-end user workflows against specs/004-rules-templates-profiles/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 models - blocks all user stories
- **User Story 1 (Phase 3)**: Depends on Phase 2 (Foundational) - MVP Milestone
- **User Story 2 (Phase 4)**: Depends on Phase 2 (Foundational) - can proceed in parallel with US1 or sequentially
- **User Story 3 (Phase 5)**: Depends on Phase 2 and registries from US1/US2
- **Polish (Phase 6)**: Depends on completion of all user stories

### User Story Dependencies

- **User Story 1 (P1)**: Independent of US2 and US3. Consumes Rules and Profiles foundational engines.
- **User Story 2 (P2)**: Independent of US1; depends on TemplateEngine foundational implementation.
- **User Story 3 (P3)**: Queries registries established in US1, US2, and standard definitions.

---

## Parallel Execution Opportunities

- **Phase 1 Models**: T001, T002, T003, T004 can be created concurrently across separate model files.
- **Phase 3 Tests & Models**: T010 (`tests/test_rules.py`) and T011 (`tests/test_profiles.py`) can be written in parallel.
- **Phase 4 Templates**: T014 (template tests) and T015 (Jinja2 blueprints) can be authored in parallel.
- **Phase 5 CLI**: T018 (CLI tests) and T019 (skill/agent definitions) can be developed in parallel.
- **Phase 6 Polish**: T023 (mypy) and T024 (ruff) can be executed concurrently.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Models setup (T001 - T004)
2. Complete Phase 2: Foundational registries & engines (T005 - T009)
3. Complete Phase 3: User Story 1 (T010 - T013)
4. **STOP and VALIDATE**: Test User Story 1 independently via `pytest tests/test_rules.py tests/test_profiles.py`

### Incremental Delivery

1. Phase 1 + Phase 2 → Core registries operational
2. Phase 3 (US1) → Canonical rules and composable technology profiles validated (MVP)
3. Phase 4 (US2) → Blueprints and Jinja2 rendering engine validated
4. Phase 5 (US3) → CLI discovery (`ai list`) validated
5. Phase 6 → 100% test pass rate, 0 lint errors, 0 mypy errors, >= 90% coverage

