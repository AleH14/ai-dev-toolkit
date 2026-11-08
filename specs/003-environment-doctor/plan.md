# Implementation Plan: Environment Discovery & Doctor Subsystem (SPEC-003)

**Branch**: `003-environment-doctor` | **Date**: 2026-11-07 | **Spec**: [`specs/003-environment-doctor/spec.md`](spec.md)

**Input**: Feature specification from [`specs/003-environment-doctor/spec.md`](spec.md) and interface contracts in [`specs/003-environment-doctor/contracts/`](contracts/)

---

## Summary

Implement the Environment Discovery and Doctor subsystem for **AI Dev Toolkit** (`SPEC-003`). This subsystem delivers cross-platform toolchain discovery, non-invasive process execution with timeouts, in-memory secret sanitization, a 6-tier classification status model, and rich terminal and JSON reporting for `ai doctor` across 10 core developer tools (Git, GitHub CLI, Docker, Docker Compose, Python, Node.js, npm, uv, AWS CLI, and Terraform).

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `typer` (CLI), `pydantic>=2.7` (validation & modeling), `rich` (terminal tables & formatting), standard library `shutil`, `subprocess`, `re`, `platform`  
**Storage**: None (in-memory diagnostic probes only)  
**Testing**: `pytest`, `pytest-cov`, `typer.testing.CliRunner`, mock subprocess execution  
**Target Platform**: Linux, macOS, Windows (cross-platform parity)  
**Project Type**: CLI command & diagnostic engine  
**Performance Goals**: Full 10-tool scan completes in < 3.0s; timeout capped at 5.0s per probe  
**Constraints**: 100% secret redaction (no credentials in logs); non-modifying read-only probes; no hanging processes  
**Scale/Scope**: 10 developer tools, 6 lifecycle states, `ai doctor` command implementation  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks | `shutil.which` handles Windows `.exe`/`.cmd`/`.bat` and POSIX binaries transparently | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies; separation of concerns | Discovery engine (`detect/`) decoupled from CLI presentation (`cli/doctor.py`) | **PASS** |
| **3. Agent-Agnostic Core** | Canonical foundation without agent coupling | Tool detection discovers system toolchains independently of any single agent | **PASS** |
| **4. Specification-Driven Dev** | Approved specs and traceable plans | SPEC-003 plan maps directly to requirements FR-001 through FR-008 | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; strict data models | `ToolDefinition`, `ToolDetectionResult`, `EnvironmentReport` modeled in Pydantic v2 | **PASS** |
| **6. Developer Experience** | Predictable Typer CLI with standard exit codes & `--json` | Standard exit codes (0, 2, 3) and JSON payload contract documented | **PASS** |
| **7. Strict Security** | Zero secrets in configs; regex redaction in diagnostics | In-memory regex sanitizer masks GitHub tokens, AWS keys, JWTs, and private keys | **PASS** |
| **8. Comprehensive QA** | Hermetic automated tests with mock execution | Unit tests with mocked `subprocess.run` covering all 6 status states and timeouts | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Conventional commit format documented; zero automated git mutations | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All contracts, research, and quickstart scenarios fully defined | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/003-environment-doctor/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── doctor-cli-contract.md
│   └── detector-engine-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository root layout to be implemented)

```text
src/
└── ai_dev_toolkit/
    ├── cli/
    │   └── doctor.py         # Full implementation of 'ai doctor' CLI command
    └── detect/
        ├── __init__.py       # Package exports
        ├── models.py         # ToolStatus, ToolDefinition, ToolDetectionResult, EnvironmentReport
        ├── sanitizer.py      # In-memory regex secret redaction
        ├── runner.py         # Safe subprocess execution with timeout and shutil.which
        ├── definitions.py    # Registry of the 10 core developer tool definitions
        └── engine.py         # DetectEngine coordinating probing, evaluation, and health score

tests/
├── test_sanitizer.py        # Tests for secret redaction patterns
├── test_detect_engine.py    # Unit tests for tool probing, state transitions, and timeouts
└── test_doctor_cli.py       # Integration tests for 'ai doctor' CLI command, flags, and exit codes
```

**Structure Decision**: Implements the detection subsystem in `src/ai_dev_toolkit/detect/` cleanly decoupled from presentation logic in `src/ai_dev_toolkit/cli/doctor.py`.

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
