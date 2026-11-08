---
description: "Task list for Project Foundation, Packaging & CLI Core (SPEC-002)"
---

# Tasks: Project Foundation, Packaging & CLI Core (SPEC-002)

**Input**: Design documents from [`specs/002-project-foundation/`](.)  
**Prerequisites**: [`plan.md`](plan.md), [`spec.md`](spec.md), [`research.md`](research.md), [`data-model.md`](data-model.md), [`contracts/`](contracts/)  
**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`[US1]`, `[US2]`, `[US3]`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, directory structure, and packaging configuration

- [X] T001 Initialize project directory layout (`src/ai_dev_toolkit/cli`, `src/ai_dev_toolkit/config`, `tests`) per implementation plan
- [X] T002 Create `pyproject.toml` with `hatchling` build system, Python `>=3.11`, dependencies (`typer`, `pydantic>=2.7`, `pyyaml`, `jinja2`, `platformdirs`, `rich`), dev dependencies (`pytest`, `pytest-cov`, `ruff`, `mypy`), and console script `ai = "ai_dev_toolkit.cli.main:app"`
- [X] T003 [P] Configure tool configurations in `pyproject.toml` for `ruff`, `mypy`, and `pytest`
- [X] T004 Run `uv sync` to establish the virtual environment and generate `uv.lock`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure and package markers required before implementing user stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Create package entrypoint with version string `__version__ = "0.1.0"` in `src/ai_dev_toolkit/__init__.py` and PEP 561 marker `src/ai_dev_toolkit/py.typed`
- [X] T006 [P] Implement `CLIState` runtime context dataclass (`is_json`, `is_quiet`, `is_verbose`, `config_override_path`) in `src/ai_dev_toolkit/cli/state.py`
- [X] T007 [P] Create shared test fixtures and `CliRunner` helper in `tests/conftest.py`

**Checkpoint**: Foundation ready — user story implementation can now begin.

---

## Phase 3: User Story 1 - Command-Line Interface Foundation & Discovery (Priority: P1) 🎯 MVP

**Goal**: Deliver the primary `ai` CLI binary with global flags (`--version`, `--json`, `--quiet`, `--verbose`), standard exit codes, and `--help` output.

**Independent Test**: Execute `uv run ai --version`, `uv run ai --version --json`, and `uv run ai --help`, verifying clean output, exit code `0`, and structured JSON schema compliance.

### Tests for User Story 1 ⚠️
- [X] T008 [P] [US1] Create test suite for CLI entrypoint, `--version`, `--help`, and invalid option exit codes in `tests/test_cli.py`

### Implementation for User Story 1
- [X] T009 [US1] Implement root Typer application with global options (`--version`, `--json`, `--quiet`, `--verbose`) and standardized exit codes (0, 1, 2, 130) in `src/ai_dev_toolkit/cli/main.py`
- [X] T010 [US1] Implement JSON serialization for `--version --json` conforming to `cli-entrypoint-contract.md` in `src/ai_dev_toolkit/cli/main.py`

**Checkpoint**: At this point, User Story 1 is fully functional and testable as an MVP.

---

## Phase 4: User Story 2 - Cross-Platform Configuration Management (Priority: P2)

**Goal**: Deliver cross-platform configuration discovery via `platformdirs`, strict Pydantic v2 schema validation, and safe YAML loading with fallback to default settings.

**Independent Test**: Load configuration with no config file present to verify defaults, load valid YAML to verify overrides, and load malformed YAML to verify structured `ConfigValidationError`.

### Tests for User Story 2 ⚠️
- [X] T011 [P] [US2] Create test suite for configuration models, loader, and validation error reporting in `tests/test_config.py`

### Implementation for User Story 2
- [X] T012 [P] [US2] Implement `OutputFormat` enum, `UserPreferences` model (`extra="forbid"`), and `ToolkitConfig` model (`extra="forbid"`, semver `schema_version`) in `src/ai_dev_toolkit/config/models.py`
- [X] T013 [P] [US2] Implement `ConfigValidationError` with line and field formatting in `src/ai_dev_toolkit/config/errors.py`
- [X] T014 [US2] Implement cross-platform directory resolution and YAML loading (`load_config`, `save_config`, `get_global_config_path`) using `platformdirs` and `pyyaml` in `src/ai_dev_toolkit/config/loader.py`
- [X] T015 [US2] Integrate configuration loader with CLI runtime state in `src/ai_dev_toolkit/cli/main.py`

**Checkpoint**: At this point, User Stories 1 AND 2 work together independently.

---

## Phase 5: User Story 3 - Extensible Subsystem Command Stubs (Priority: P3)

**Goal**: Register top-level command stubs (`doctor`, `init`, `sync`, `list`) in the Typer CLI with argument parsing, option flags, and informative notices.

**Independent Test**: Execute `uv run ai doctor --help`, `uv run ai init --help`, `uv run ai sync --help`, and `uv run ai list --help` to verify option declarations matching interface contracts.

### Tests for User Story 3 ⚠️
- [X] T016 [P] [US3] Create test suite for sub-command router registrations and option validation in `tests/test_stubs.py`

### Implementation for User Story 3
- [X] T017 [P] [US3] Implement `ai doctor` command stub with `--strict` and `--json` flags in `src/ai_dev_toolkit/cli/doctor.py`
- [X] T018 [P] [US3] Implement `ai init` command stub with `--profile`, `--agent`, `--force`, `--dry-run`, and `--json` flags in `src/ai_dev_toolkit/cli/init.py`
- [X] T019 [P] [US3] Implement `ai sync` command stub with `--dry-run`, `--check`, and `--json` flags in `src/ai_dev_toolkit/cli/sync.py`
- [X] T020 [P] [US3] Implement `ai list` command stub with argument choices (`profiles`, `rules`, `skills`, `agents`) and `--json` flag in `src/ai_dev_toolkit/cli/list_cmd.py`
- [X] T021 [US3] Register sub-command routers in root application in `src/ai_dev_toolkit/cli/main.py`

**Checkpoint**: All three user stories are now implemented, registered, and verifiable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Linting, formatting, type checking, and end-to-end validation

- [X] T022 [P] Validate code formatting and linting across all files with `uv run ruff check` and `uv run ruff format --check`
- [X] T023 [P] Validate static typing across the package with `uv run mypy src/ai_dev_toolkit`
- [X] T024 Run full test suite with coverage reporting via `uv run pytest --cov=ai_dev_toolkit`
- [X] T025 Execute manual validation scenarios from `specs/002-project-foundation/quickstart.md`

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
All 25 tasks are completed, tested, and verified.
