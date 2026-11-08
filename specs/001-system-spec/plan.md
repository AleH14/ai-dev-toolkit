# Implementation Plan: Master System Specification (SPEC-001)

**Branch**: `001-system-spec` | **Date**: 2026-11-07 | **Spec**: [`specs/001-system-spec/spec.md`](spec.md)

**Input**: Feature specification from [`specs/001-system-spec/spec.md`](spec.md) and governing document [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md)

---

## Summary

Establish the Master System Specification and architectural blueprint for **AI Dev Toolkit** (`SYS-SPEC-001`). This foundational milestone defines the system boundaries, 11 decoupled subsystems, canonical resource models, 3 target agent adapters (OpenAI Codex, GitHub Copilot, Claude Code), 6-tier environment tool discovery, 3-way synchronization manifest architecture, and the 7-phase implementation roadmap.

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `uv` (packaging), `Typer` (CLI), `Pydantic v2` (validation & modeling), `PyYAML` (config), `Jinja2` (templating), `platformdirs` (system directories)  
**Storage**: Local filesystem (`.ai/config.yaml`, `.ai/sync-manifest.json`, `~/.config/ai-dev-toolkit/`)  
**Testing**: `pytest` (unit, integration, and contract suites) with matrix CI testing  
**Target Platform**: Linux, macOS, and Windows (first-class cross-platform parity)  
**Project Type**: CLI tool and extensible library  
**Performance Goals**: `ai --version` / `ai --help` < 150ms; `ai doctor` full scan < 3.0s  
**Constraints**: Zero secret leakage (mandatory regex redaction); zero silent file overwrites; no unapproved git mutations  
**Scale/Scope**: 11 core subsystems decomposed across 7 sequenced feature specifications (`SPEC-001` through `SPEC-007`)  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks in core | Standard `pathlib.Path`, `platformdirs`, and `shutil.which` defined across all interfaces | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies across 7 layers | CLI -> Core -> (Config, Detect, Rules, Templates, Adapters) -> Disk | **PASS** |
| **3. Agent-Agnostic Core** | Single canonical source of truth for rules & skills | Adapters translate canonical resources; core has zero agent coupling | **PASS** |
| **4. Specification-Driven Dev** | Approved specs with clear acceptance criteria | SPEC-001 fully specified with traceability to constitution | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; non-destructive templating | Pydantic v2 models defined; 3-way checksum comparison mandated | **PASS** |
| **6. Developer Experience** | Predictable Typer CLI with standard exit codes & `--json` | Standardized exit codes (0, 1, 2, 3, 4, 130) and JSON contracts documented | **PASS** |
| **7. Strict Security** | Zero secrets in configs; regex redaction in diagnostics | In-memory redaction filter and path traversal guards designed | **PASS** |
| **8. Comprehensive QA** | Multi-OS automated testing | Cross-platform matrix testing with pytest specified | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Commit format enforced; automated git push prohibited | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All 16 architectural sections and 5 Mermaid diagrams complete | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/001-system-spec/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── cli-contract.md
│   ├── agent-adapter-contract.md
│   └── tool-detector-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository layout for subsequent implementation features)

```text
src/
└── ai_dev_toolkit/
    ├── __init__.py
    ├── cli/             # Typer CLI commands & formatting
    ├── core/            # High-level orchestration engines
    ├── config/          # Pydantic v2 schemas & YAML loading
    ├── detect/          # Cross-platform environment & tool discovery
    ├── rules/           # 8-domain canonical rule library & resolvers
    ├── templates/       # Jinja2 templates & non-destructive mergers
    ├── skills/          # Procedural AI agent skills & workflows
    ├── profiles/        # Composable technology profiles
    ├── adapters/        # Agent-specific adapters (Codex, Copilot, Claude)
    ├── init/            # 11-step project bootstrapping engine
    ├── sync/            # 3-way checksum synchronization & drift detection
    └── report/          # Rich diagnostic & status reporting

tests/
├── unit/                # Fast hermetic unit tests
├── integration/         # Multi-subsystem mock filesystem tests
└── contract/            # CLI flag & schema validation tests
```

**Structure Decision**: Standard Python `src/` layout managed by `uv`. Isolates all 11 subsystems into clean, decoupled subpackages with 1:1 traceability to architectural boundaries.

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
