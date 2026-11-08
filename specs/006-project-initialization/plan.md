# Implementation Plan: Project Initialization Workflow (SPEC-006)

**Branch**: `006-project-initialization` | **Date**: 2026-11-07 | **Spec**: [`specs/006-project-initialization/spec.md`](spec.md)

**Input**: Feature specification from [`specs/006-project-initialization/spec.md`](spec.md), data model from [`data-model.md`](data-model.md), and interface contracts in [`contracts/`](contracts/)

---

## Summary

Implement the comprehensive 11-step project initialization workflow for AI Dev Toolkit (`SPEC-006`). Build `TraitDetector` to infer technology stacks from repository marker files, `InitOrchestrator` to synthesize composable profiles (`SPEC-004`), documentation blueprints (`SPEC-004`), and agent adapters (`SPEC-005`), and full CLI implementation of `ai init` with `--dry-run`, `--force`, Rich summary reporting, and `.ai/sync-manifest.json` generation.

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `pydantic>=2.7` (models & validation), `jinja2>=3.1` (blueprints), `pyyaml` (config persistence), `rich` (tables & prompts), `typer` (CLI commands)  
**Storage**: Filesystem generation of documentation, agent instructions, `.ai/config.yaml`, and `.ai/sync-manifest.json`  
**Testing**: `pytest`, `pytest-cov`, `typer.testing.CliRunner`, `tmp_path` fixtures  
**Target Platform**: Linux, macOS, Windows (cross-platform parity using `pathlib.Path`)  
**Project Type**: Orchestration engine & CLI sub-command  
**Performance Goals**: Dry-run execution < 200ms; disk initialization < 500ms  
**Constraints**: Non-destructive defaults (existing files skipped unless `--force`); `.bak` backups on forced overwrites; strict JSON serialization for `--json`  
**Scale/Scope**: 11 lifecycle steps, 5 stack trait detectors, 5 agent adapters, manifest tracking, `ai init` CLI  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks | `pathlib.Path` relative paths used exclusively; no hardcoded path separators | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies across engine modules | `init` imports from `rules`, `profiles`, `templates`, and `adapters`; core never imports `init` | **PASS** |
| **3. Agent-Agnostic Core** | Canonical source of truth for all rules & templates | Blueprints and rules remain agent-neutral; agent adapters generate agent files | **PASS** |
| **4. Specification-Driven Dev** | Approved specs and traceable plans | SPEC-006 spec, research, data model, contracts, and quickstart fully defined | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; reproducible outputs | `SyncManifest` SHA-256 hashes record baseline state for future synchronization | **PASS** |
| **6. Developer Experience** | Predictable CLI with standard exit codes & `--json` | `ai init` supports Rich table output, `--dry-run`, and clean `--json` schema | **PASS** |
| **7. Strict Security** | Non-destructive defaults; zero credential leaks | Pre-existing files preserved by default; `--force` creates `.bak` copies | **PASS** |
| **8. Comprehensive QA** | Automated hermetic unit and contract testing | Test suite covering detector, orchestrator, dry-run, idempotency, and CLI | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Conventional commit format documented; zero automated git mutations | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All contracts, research, and quickstart scenarios fully defined | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/006-project-initialization/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   ├── init-engine-contract.md
│   └── init-cli-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository layout to be implemented)

```text
src/
└── ai_dev_toolkit/
    ├── init/
    │   ├── __init__.py         # Package exports
    │   ├── models.py           # FileAction, FileOperation, DiscoveredTrait, SyncManifest, InitOptions, InitializationReport
    │   ├── detector.py         # TraitDetector (discovers Python, Node, Docker, Cloud, Git)
    │   └── orchestrator.py     # InitOrchestrator (11-step lifecycle engine)
    └── cli/
        └── init.py             # Full implementation of 'ai init' CLI command

tests/
└── test_init.py                # Comprehensive tests for detector, orchestrator, and CLI command
```

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
