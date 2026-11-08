# Implementation Plan: SPEC-007 Synchronization, Drift Detection & Safe Updates (`ai sync`)

**Branch**: `007-synchronization-engine` | **Date**: 2026-11-07 | **Spec**: [`spec.md`](spec.md)

**Input**: Feature specification from `/specs/007-synchronization-engine/spec.md`

---

## Summary

Implement the repository synchronization and drift detection engine for AI Dev Toolkit. Deliver deterministic 3-way reconciliation (Base manifest vs Local disk vs Upstream templates/adapters) in `src/ai_dev_toolkit/sync/engine.py`, non-destructive conflict handling (`.incoming` files and `.bak` backups), CI auditing via `ai sync --check`, and the production CLI command in `src/ai_dev_toolkit/cli/sync.py`.

---

## Technical Context

**Language/Version**: Python >= 3.11 (tested on Python 3.12.14)  
**Primary Dependencies**: `pydantic v2` (`extra="forbid"`), `pyyaml`, `jinja2`, `typer`, `rich`, `hashlib`  
**Storage**: Local filesystem (`.ai/config.yaml`, `.ai/sync-manifest.json`, local project files)  
**Testing**: `pytest`, `pytest-cov`, `CliRunner`  
**Target Platform**: Linux, macOS, Windows (strict cross-platform path handling via `pathlib.Path`)  
**Project Type**: CLI tool & core orchestration subsystem  
**Performance Goals**: 3-way drift analysis < 200ms; synchronization execution < 500ms  
**Constraints**: Zero data clobbering; strictly preserve user edits unless `--force` is used  
**Scale/Scope**: Reconciling projects tracking 5 to 50+ canonical blueprints, rules, and agent instruction files  

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [X] **Principle 1 (Cross-Platform Parity)**: All path manipulations use `pathlib.Path`; UTF-8 encoding is explicit for all file I/O; no OS-specific assumptions.
- [X] **Principle 2 (Modular Architecture)**: Synchronization logic isolated in `ai_dev_toolkit.sync`; CLI formatting isolated in `ai_dev_toolkit.cli.sync`.
- [X] **Principle 3 (Agent-Agnostic Core)**: Synthesizes active profiles and adapters generically without hardcoding agent specifics into the sync core.
- [X] **Principle 5 (Non-Destructive Templating)**: Local edits (`Local != Base`) are never overwritten silently; conflicts write `.incoming` or `.bak` files.
- [X] **Principle 6 (Predictable Developer Experience)**: Intuitive CLI flags (`--dry-run`, `--check`, `--force`, `--strategy`, `--json`); predictable exit codes (0 = clean, 1 = drift/conflict, 2 = usage/uninitialized).
- [X] **Principle 7 (Strict Security & Secret Hygiene)**: Path traversal forbidden; file manipulations restricted to target repository root.
- [X] **Principle 8 (Testing & Quality Assurance)**: Full unit, contract, and CLI test coverage >= 90%.
- [X] **Principle 9 (Version Control Hygiene)**: No automated git operations; conventional commits.

---

## Project Structure

### Documentation (this feature)

```text
specs/007-synchronization-engine/
├── plan.md              # Implementation plan
├── research.md          # Phase 0: 3-way merge research & conflict strategies
├── data-model.md        # Phase 1: DriftStatus, SyncAction, SyncReport schemas
├── quickstart.md        # Phase 1: Validation scenarios & API examples
├── contracts/           # Phase 1: Interface contracts for engine & CLI
│   ├── sync-engine-contract.md
│   └── sync-cli-contract.md
└── checklists/
    └── requirements.md  # Spec quality checklist
```

### Source Code Layout

```text
src/ai_dev_toolkit/
├── sync/
│   ├── __init__.py      # Package exports (SyncEngine, models, SyncError)
│   ├── models.py        # DriftStatus, SyncAction, SyncFileResult, SyncOptions, SyncReport
│   └── engine.py        # SyncEngine (3-way analysis, reconciler, manifest updater)
└── cli/
    └── sync.py          # ai sync CLI command with Rich tables & JSON output

tests/
└── test_sync.py         # Comprehensive unit, integration, and CLI tests
```

**Structure Decision**: Modular subsystem in `src/ai_dev_toolkit/sync/` mirroring `init/`, `detect/`, `adapters/`, `profiles/`, and `rules/`.

---

## Complexity Tracking

No constitutional violations or unjustified complexity introduced. Reuses existing `ProfileRegistry`, `RulesRegistry`, `TemplateEngine`, `AdapterRegistry`, and `SyncManifest` schemas.
