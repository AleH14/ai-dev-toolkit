# Implementation Plan: Native Claude Code Integration

**Branch**: `008-claude-code-integration` | **Date**: 2026-11-20 | **Spec**: [`spec.md`](spec.md)

## Summary

Extend `ClaudeAdapter` from one artifact (`CLAUDE.md`) to a full `.claude/` tree. The adapter
contract (`generate(context) -> list[AgentOutputArtifact]`) does not change, so `ai init` and
`ai sync` pick up the new files with no engine changes.

## Technical Context

- **Language**: Python 3.11+, Pydantic v2, stdlib `json`.
- **Testing**: pytest (TDD per Constitution Principle 8), ruff, mypy strict.
- **Constraints**: deterministic output; cross-platform `pathlib.Path`; no new dependencies.

## Design

### Generated tree

```text
CLAUDE.md                              # slim index
.claude/
  settings.json                        # permissions allow / ask / deny
  rules/{core,standards,git,security,testing,documentation,communication,agent_behavior}.md
  skills/{sdd-workflow,doctor-environment,git-workflow}/SKILL.md
  agents/{code-reviewer,spec-writer}.md
```

### Module layout

| File | Change |
|------|--------|
| `src/ai_dev_toolkit/skills/models.py` | Add `instructions: str = ""` to `SkillDefinition`. |
| `src/ai_dev_toolkit/skills/definitions.py` | Add instruction bodies for the 3 skills. |
| `src/ai_dev_toolkit/adapters/claude_assets.py` | New: `ClaudeSubagent` model, `CLAUDE_SUBAGENTS`, `CLAUDE_PERMISSIONS`. |
| `src/ai_dev_toolkit/adapters/claude.py` | Rewrite `generate()` / `target_files` into per-artifact helpers. |
| `src/ai_dev_toolkit/adapters/definitions.py` | Update `claude` `target_files` to the full list. |
| `tests/test_claude_adapter.py` | New: SPEC-008 unit + integration tests. |

### Settings JSON

Serialized with `json.dumps(data, indent=2, sort_keys=False) + "\n"` from a fixed, ordered dict
built in code. Lists keep declaration order, so output is stable.

### Frontmatter

Skills and subagents use YAML frontmatter written by hand (simple `key: value` lines). Values are
single-line strings from trusted in-repo definitions; no YAML escaping beyond that is required.
Subagent `tools` is a comma-separated string (Claude Code format).

## Risks

- **Existing projects**: after upgrade, `ai sync` sees the old `CLAUDE.md` as upstream-updated
  (clean update if untouched; `.incoming` if edited) and creates the new `.claude/` files as
  missing-local. This is the intended SPEC-007 behavior.
- **`ai list skills` JSON**: gains an `instructions` key. Additive change.
