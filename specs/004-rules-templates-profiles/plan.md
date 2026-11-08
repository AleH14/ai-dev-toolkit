# Implementation Plan: Canonical Rules, Profiles & Template Engine (SPEC-004)

**Branch**: `004-rules-templates-profiles` | **Date**: 2026-11-07 | **Spec**: [`specs/004-rules-templates-profiles/spec.md`](spec.md)

**Input**: Feature specification from [`specs/004-rules-templates-profiles/spec.md`](spec.md) and interface contracts in [`specs/004-rules-templates-profiles/contracts/`](contracts/)

---

## Summary

Implement the canonical rules, composable profiles, and sandboxed template rendering engine for **AI Dev Toolkit** (`SPEC-004`). This milestone establishes the single source of truth for the toolkit: 8 rule domains (`core`, `standards`, `git`, `security`, `testing`, `documentation`, `communication`, `agent_behavior`), 5 composable technology profiles (`python`, `node`, `docker`, `cloud`, `ml`) with cycle detection, 6 canonical Jinja2 blueprints (`AGENTS.md.j2`, `SPEC.md.j2`, `PLAN.md.j2`, `ARCHITECTURE.md.j2`, `TASK.md.j2`, `README.md.j2`), and the interactive `ai list` command.

---

## Technical Context

**Language/Version**: Python >= 3.11  
**Primary Dependencies**: `jinja2>=3.1` (templating), `pydantic>=2.7` (validation & models), `typer` (CLI), `rich` (tables & formatting)  
**Storage**: File-based Jinja2 blueprints under package directory (`src/ai_dev_toolkit/templates/blueprints/`)  
**Testing**: `pytest`, `pytest-cov`, `typer.testing.CliRunner`  
**Target Platform**: Linux, macOS, Windows (cross-platform parity)  
**Project Type**: Domain engine & CLI command  
**Performance Goals**: Template rendering < 50ms; profile composition < 10ms  
**Constraints**: Strict Jinja2 variables (zero silent undefined omissions); cycle detection in profile extension graphs; zero agent-specific syntax in canonical rules  
**Scale/Scope**: 8 rule domains, 5 composable profiles, 6 canonical templates, `ai list` command  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Assessment | Gate Status |
|:---|:---|:---|:---:|
| **1. Cross-Platform Parity** | Support Linux, macOS, Windows without OS-specific leaks | Standard `pathlib.Path` and Jinja2 package/file loaders used exclusively | **PASS** |
| **2. Modular Architecture** | Unidirectional dependencies across engine modules | `rules/`, `profiles/`, and `templates/` cleanly decoupled from CLI presentation | **PASS** |
| **3. Agent-Agnostic Core** | Canonical source of truth for all rules & templates | Rules and templates contain zero agent-specific syntax; pure canonical markdown | **PASS** |
| **4. Specification-Driven Dev** | Approved specs and traceable plans | SPEC-004 plan addresses requirements FR-001 through FR-008 | **PASS** |
| **5. Deterministic Configuration** | Pydantic validation; non-destructive templating | `StrictUndefined` Jinja2 environment prevents silent omissions | **PASS** |
| **6. Developer Experience** | Predictable Typer CLI with standard exit codes & `--json` | `ai list` supports `--json` and table views with category routing | **PASS** |
| **7. Strict Security** | Safe Jinja2 rendering; no arbitrary code execution | Sandboxed Jinja2 environment; zero evaluation of unsafe Python builtins | **PASS** |
| **8. Comprehensive QA** | Automated hermetic unit and contract testing | Test suites with pytest covering composition, cycle detection, and rendering | **PASS** |
| **9. Git Hygiene** | Conventional Commits; no unapproved mutations | Conventional commit format documented; zero automated git mutations | **PASS** |
| **10. Living Documentation** | Synchronized markdown specs and practical examples | All contracts, research, and quickstart scenarios fully defined | **PASS** |

*All gates PASSED post-design.*

---

## Project Structure

### Documentation (this feature)

```text
specs/004-rules-templates-profiles/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── list-cli-contract.md
│   ├── rules-engine-contract.md
│   ├── profile-engine-contract.md
│   └── template-engine-contract.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository layout to be implemented)

```text
src/
└── ai_dev_toolkit/
    ├── cli/
    │   └── list_cmd.py       # Full implementation of 'ai list' command
    ├── rules/
    │   ├── __init__.py       # Package exports
    │   ├── models.py         # Rule, RuleDomain
    │   ├── definitions.py    # Standard canonical rules (8 domains)
    │   └── registry.py       # RulesRegistry (filtering, validation)
    ├── profiles/
    │   ├── __init__.py       # Package exports
    │   ├── models.py         # TechnologyProfile, CompositeProfile
    │   ├── definitions.py    # Standard profiles (python, node, docker, cloud, ml)
    │   └── engine.py         # ProfileRegistry, cycle detection & composition
    └── templates/
        ├── __init__.py       # Package exports
        ├── models.py         # TemplateDefinition, RenderContext
        ├── engine.py         # TemplateEngine (Jinja2, ChoiceLoader, StrictUndefined)
        └── blueprints/       # Canonical Jinja2 template files
            ├── AGENTS.md.j2
            ├── SPEC.md.j2
            ├── PLAN.md.j2
            ├── ARCHITECTURE.md.j2
            ├── TASK.md.j2
            └── README.md.j2

tests/
├── test_rules.py             # Tests for rules registry, domains, and filtering
├── test_profiles.py          # Tests for profile composition, inheritance, and cycle detection
├── test_templates.py         # Tests for Jinja2 template rendering, context, and overrides
└── test_list_cli.py          # Tests for 'ai list' CLI categories, tables, and JSON outputs
```

**Structure Decision**: Fully decouples `rules/`, `profiles/`, and `templates/` into standalone modules with high cohesion, ready for consumption by agent adapters in `SPEC-005` and project initialization in `SPEC-006`.

---

## Complexity Tracking

> **Constitution Check passed with zero violations. No complexity exemptions required.**
