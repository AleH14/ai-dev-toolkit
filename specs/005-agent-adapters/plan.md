# Implementation Plan: AI Agent Integration Adapters (SPEC-005)

**Branch**: `005-agent-adapters` | **Date**: 2026-11-07 | **Spec**: [`specs/005-agent-adapters/spec.md`](spec.md)

**Input**: Feature specification from [`specs/005-agent-adapters/spec.md`](spec.md), data model from [`data-model.md`](data-model.md), and interface contracts in [`contracts/`](contracts/)

---

## Summary

Implement dedicated translation adapters for 5 AI coding agents: GitHub Copilot, Claude Code, OpenAI Codex, Google Antigravity, and Cognition Devin. Each adapter transforms canonical rules, active technology profiles, and required runtime tools into target agent native instructions without polluting core business logic. Establish `BaseAgentAdapter` interface, `AgentOutputArtifact` model, and `AdapterRegistry` with path conflict detection.

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `pydantic>=2.7` (models & validation), `jinja2>=3.1` (native template rendering), `rich` (CLI formatting), `typer` (CLI commands)  
**Storage**: In-memory generation returning `AgentOutputArtifact` with SHA-256 content hashes (disk I/O delegated to `SPEC-006` / `SPEC-007`)  
**Testing**: `pytest`, `pytest-cov`, `typer.testing.CliRunner`  
**Target Platform**: Linux, macOS, Windows (cross-platform parity using `pathlib.Path`)  
**Project Type**: Translation engine & adapter library  
**Performance Goals**: Sub-15ms generation per agent; sub-50ms for simultaneous 5-agent batch generation  
**Constraints**: Zero agent-specific syntax in canonical rules; deterministic SHA-256 hashes; zero filesystem mutations during adapter execution (dry-run pure function)  
**Scale/Scope**: 5 agent adapters (Copilot, Claude, Codex, Antigravity, Devin), `AdapterRegistry`, `ai list agents` integration  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks | `pathlib.Path` relative paths used exclusively; no hardcoded path separators | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies across engine modules | Adapters import from `rules` and `profiles`; core rules never import adapters | **PASS** |
| **3. Agent-Agnostic Core** | Canonical source of truth for all rules & templates | Agent-specific logic strictly isolated in `adapters/`; canonical rules remain untouched | **PASS** |
| **4. Specification-Driven Dev** | Approved specs and traceable plans | SPEC-005 spec, research, data model, contracts, and quickstart fully defined | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; reproducible outputs | `AgentOutputArtifact` SHA-256 hashes guarantee deterministic synchronization | **PASS** |
| **6. Developer Experience** | Predictable CLI with standard exit codes & `--json` | `ai list agents` reflects all 5 supported adapters with table and JSON outputs | **PASS** |
| **7. Strict Security** | Non-destructive defaults; zero credential leaks | Adapters produce in-memory artifacts without touching disk; zero secret handling | **PASS** |
| **8. Comprehensive QA** | Automated hermetic unit and contract testing | Test suite with pytest covering individual adapters, registry, and CLI listing | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Conventional commit format documented; zero automated git mutations | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All contracts, research, and quickstart scenarios fully defined | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/005-agent-adapters/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   ├── adapter-interface-contract.md
│   └── adapter-registry-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository layout to be implemented)

```text
src/
└── ai_dev_toolkit/
    ├── adapters/
    │   ├── __init__.py         # Package exports
    │   ├── base.py             # BaseAgentAdapter abstract base class
    │   ├── models.py           # AgentOutputArtifact, AdapterContext, AgentDefinition
    │   ├── registry.py         # AdapterRegistry (lookup, validation, conflict detection)
    │   ├── copilot.py          # CopilotAdapter (.github/copilot-instructions.md)
    │   ├── claude.py           # ClaudeAdapter (CLAUDE.md)
    │   ├── codex.py            # CodexAdapter (.codex/instructions.md)
    │   ├── antigravity.py      # AntigravityAdapter (AGENTS.md, .agent/rules/*.md)
    │   ├── devin.py            # DevinAdapter (.devin/instructions.md)
    │   └── definitions.py      # STANDARD_AGENTS registry definitions
    └── cli/
        └── list_cmd.py         # Updated to display all 5 agents

tests/
└── test_adapters.py            # Comprehensive tests for all 5 adapters and registry
```

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
