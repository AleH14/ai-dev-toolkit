# Implementation Plan: Project Foundation, Packaging & CLI Core (SPEC-002)

**Branch**: `002-project-foundation` | **Date**: 2026-11-07 | **Spec**: [`specs/002-project-foundation/spec.md`](spec.md)

**Input**: Feature specification from [`specs/002-project-foundation/spec.md`](spec.md) and interface contracts in [`specs/002-project-foundation/contracts/`](contracts/)

---

## Summary

Implement the packaging foundation and CLI framework for **AI Dev Toolkit** (`SPEC-002`). This includes establishing the `src/` layout managed by `uv`, setting up `pyproject.toml` with `hatchling`, implementing the root `Typer` CLI application with global flags (`--version`, `--json`, `--quiet`, `--verbose`), registering sub-command stubs (`doctor`, `init`, `sync`, `list`), building the Pydantic v2 configuration engine with cross-platform `platformdirs` resolution, and setting up automated `pytest` test suites.

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `typer` (CLI), `pydantic>=2.7` (validation), `pyyaml` (config), `jinja2` (templating), `platformdirs` (directories), `rich` (terminal formatting)  
**Storage**: Filesystem (`pyproject.toml`, `config.yaml`)  
**Testing**: `pytest`, `pytest-cov`, `typer.testing.CliRunner`  
**Target Platform**: Linux, macOS, Windows (cross-platform parity)  
**Project Type**: CLI application & reusable library  
**Performance Goals**: `ai --version` / `ai --help` < 150ms execution time  
**Constraints**: Zero external dependencies beyond approved stack; strictly decoupled presentation and config logic; hermetic tests  
**Scale/Scope**: Root package setup, core CLI entrypoint, configuration loader, and foundational test harness  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks | Standard `platformdirs.user_config_dir` and `pathlib.Path` used for all file operations | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies; separation of concerns | CLI presentation tier (`cli/`) separated from configuration engine (`config/`) | **PASS** |
| **3. Agent-Agnostic Core** | Canonical foundation without agent coupling | Foundation and CLI core have zero dependencies on specific agent formats | **PASS** |
| **4. Specification-Driven Dev** | Approved specs and traceable plans | SPEC-002 plan directly addresses requirements FR-001 through FR-008 | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; no silent overwrites | Pydantic v2 strict models (`extra="forbid"`) and safe fallback loader | **PASS** |
| **6. Developer Experience** | Predictable Typer CLI with standard exit codes & `--json` | Standard exit codes (0, 1, 2, 130) and `--json` support designed into root callback | **PASS** |
| **7. Strict Security** | Zero secrets in configs; safe YAML parsing | `yaml.safe_load` enforced; no secret storage in `ToolkitConfig` schema | **PASS** |
| **8. Comprehensive QA** | Hermetic automated tests | Tests using `CliRunner` and `tmp_path` fixtures with `pytest` | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Conventional commit format documented; zero automated git mutations | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All contracts, research, and quickstart scenarios fully defined | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/002-project-foundation/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── cli-entrypoint-contract.md
│   └── config-schema-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository root layout to be implemented)

```text
src/
└── ai_dev_toolkit/
    ├── __init__.py           # Package version definition
    ├── cli/
    │   ├── __init__.py
    │   ├── main.py           # Root Typer app, global options & error handlers
    │   ├── state.py          # CLIState dataclass
    │   ├── doctor.py         # Sub-command stub for 'ai doctor'
    │   ├── init.py           # Sub-command stub for 'ai init'
    │   ├── sync.py           # Sub-command stub for 'ai sync'
    │   └── list_cmd.py       # Sub-command stub for 'ai list'
    ├── config/
    │   ├── __init__.py
    │   ├── models.py         # Pydantic v2 models (ToolkitConfig, UserPreferences)
    │   ├── loader.py         # Cross-platform config discovery and YAML loader
    │   └── errors.py         # ConfigValidationError
    └── py.typed              # PEP 561 typing marker

tests/
├── conftest.py               # Shared test fixtures & CliRunner
├── test_cli.py               # CLI entrypoint, flags, version, and help tests
└── test_config.py            # Configuration loader and schema validation tests

pyproject.toml                # Project packaging, build-backend, and dependency definitions
```

**Structure Decision**: Standard Python `src/` layout managed by `uv` with `hatchling` build backend. Isolates CLI and Config modules with high cohesion and zero cross-coupling.

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
