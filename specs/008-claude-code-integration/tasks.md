# Tasks: Native Claude Code Integration

**Input**: [`spec.md`](spec.md), [`plan.md`](plan.md)

**Tests**: TDD. Each story's tests are written first and must fail before implementation.

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Foundational

- [X] T001 Add `instructions: str = ""` to `SkillDefinition` in src/ai_dev_toolkit/skills/models.py
- [X] T002 Create `ClaudeSubagent` model, `CLAUDE_SUBAGENTS`, and `CLAUDE_PERMISSIONS` in src/ai_dev_toolkit/adapters/claude_assets.py

## Phase 2: User Story 1 - Modular rules & slim CLAUDE.md (P1) 🎯 MVP

- [X] T003 [US1] Tests: 8 domain rule files, domain filtering, empty-domain placeholder, CLAUDE.md index without rule bodies, in tests/test_claude_adapter.py
- [X] T004 [US1] Implement rule partitioning and slim CLAUDE.md in src/ai_dev_toolkit/adapters/claude.py

## Phase 3: User Story 2 - settings.json permissions (P1)

- [X] T005 [US2] Tests: valid JSON, `$schema`, allow/ask/deny contents, no settings.local.json, determinism, in tests/test_claude_adapter.py
- [X] T006 [US2] Implement settings artifact in src/ai_dev_toolkit/adapters/claude.py

## Phase 4: User Story 3 - Skills (P2)

- [X] T007 [US3] Tests: one SKILL.md per claude-supported skill, frontmatter name/description, non-empty body, in tests/test_claude_adapter.py
- [X] T008 [US3] Write instruction bodies in src/ai_dev_toolkit/skills/definitions.py
- [X] T009 [US3] Implement skill artifacts in src/ai_dev_toolkit/adapters/claude.py

## Phase 5: User Story 4 - Subagents (P3)

- [X] T010 [US4] Tests: code-reviewer and spec-writer files, frontmatter, read-only reviewer tools, spec-template reference, in tests/test_claude_adapter.py
- [X] T011 [US4] Implement subagent artifacts in src/ai_dev_toolkit/adapters/claude.py

## Phase 6: Integration & Polish

- [X] T012 Tests: `target_files` equals generated paths; `STANDARD_AGENTS` claude entry matches adapter; no path conflicts across 5 agents, in tests/test_claude_adapter.py
- [X] T013 Update `claude` target_files in src/ai_dev_toolkit/adapters/definitions.py
- [X] T014 Integration test: `ai init` creates `.claude/` and manifest entries; `ai sync --check` in sync, in tests/test_claude_adapter.py
- [X] T015 Update README.md Claude Code section
- [X] T016 Run pytest, ruff, mypy strict
