# Feature Specification: Native Claude Code Integration (`.claude/` Directory)

**Feature Branch**: `008-claude-code-integration`

**Created**: 2026-11-20

**Status**: Draft

**Input**: User description: "Adapt the toolkit for Claude Code: the Claude adapter must generate a `.claude/` folder (rules, settings, skills, subagents), not only `CLAUDE.md`."

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Sections 4.8, 7)
**Governing Constitution**: [`memory/constitution.md`](../../memory/constitution.md)
**Preceding Features**: [`SPEC-004`](../004-rules-templates-profiles), [`SPEC-005`](../005-agent-adapters), [`SPEC-006`](../006-project-initialization), [`SPEC-007`](../007-synchronization-engine)

---

## Problem Statement

`ClaudeAdapter` (SPEC-005) emits a single `CLAUDE.md` with every canonical rule inlined.
This under-uses Claude Code's native project configuration:

1. All rules load as one monolithic memory file instead of modular `.claude/rules/*.md` files.
2. Behavioral boundaries ("never commit/push without instruction") are prose only;
   Claude Code can enforce them through `permissions` in `.claude/settings.json`.
3. `STANDARD_SKILLS` declares `claude` as a supported agent, but no skill file is generated.
4. No project subagents (`.claude/agents/*.md`) are provided for review or specification work.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Modular Rules & Slim Project Memory (Priority: P1) 🎯 MVP

As a developer using Claude Code, I need canonical rules partitioned by domain under
`.claude/rules/` and a short `CLAUDE.md` index, so that project memory stays readable and
each domain can be edited or synchronized independently.

**Independent Test**: Run `ClaudeAdapter.generate()` with a set of rules; verify one file per
`RuleDomain` under `.claude/rules/`, each containing only its domain's rules, and a `CLAUDE.md`
that links to the rule files instead of inlining rule bodies.

**Acceptance Scenarios**:

1. **Given** rules from several domains, **When** the adapter runs, **Then** it emits
   `.claude/rules/{domain}.md` for all 8 domains, each listing that domain's rules (title, id,
   mandatory flag, content).
2. **Given** a domain with no active rules, **When** the adapter runs, **Then** that domain's file
   still exists and states that no custom rules are defined.
3. **Given** any context, **When** the adapter runs, **Then** `CLAUDE.md` contains profiles,
   toolchain, behavioral boundaries, the spec-template reference, and an index of
   `.claude/rules/`, skills, and subagents, but no rule `content` bodies.

---

### User Story 2 - Enforced Permissions via `.claude/settings.json` (Priority: P1)

As a developer, I need the toolkit to generate a shared `.claude/settings.json` whose
permissions enforce the canonical safety boundaries, so that Claude Code asks before
committing or pushing and cannot read secret files.

**Independent Test**: Generate the settings artifact; parse it as JSON; verify the `permissions`
`allow` / `ask` / `deny` lists.

**Acceptance Scenarios**:

1. **Given** any context, **When** the adapter runs, **Then** `.claude/settings.json` is valid JSON
   with a `$schema` key and a `permissions` object.
2. **Given** the canonical boundaries, **Then** `git commit`, `git push`, and `gh pr create` are in
   `permissions.ask`; force-push, `git reset --hard`, and reading `.env` / `.env.*` / `secrets/**` are in
   `permissions.deny`; read-only git inspection (`git status`, `git diff`, `git log`) is in
   `permissions.allow`, plus read-only `ai doctor` / `ai list`.
3. **Given** identical input, **When** generated twice, **Then** the JSON output is byte-identical
   (sorted, stable key order; trailing newline).
4. The adapter MUST NOT generate `.claude/settings.local.json` (personal, uncommitted file).

---

### User Story 3 - Claude Code Skills (Priority: P2)

As a developer, I need every standard skill that supports `claude` rendered as
`.claude/skills/{id}/SKILL.md`, so that Claude Code can discover and invoke the toolkit's
procedural workflows (SDD cycle, environment doctor, git workflow).

**Independent Test**: Generate artifacts; verify one `SKILL.md` per supporting skill, each with
YAML frontmatter (`name`, `description`) and a non-empty instruction body.

**Acceptance Scenarios**:

1. **Given** `STANDARD_SKILLS`, **When** the adapter runs, **Then** each skill whose
   `supported_agents` includes `claude` produces `.claude/skills/{id}/SKILL.md`.
2. **Given** a generated `SKILL.md`, **Then** its frontmatter `name` equals the skill id and
   `description` equals the skill description.
3. **Given** a skill that does not list `claude`, **Then** no file is generated for it.

---

### User Story 4 - Project Subagents (Priority: P3)

As a developer, I need project subagents under `.claude/agents/`, so that Claude Code can
delegate code review and specification authoring to focused agents bound by the canonical rules.

**Independent Test**: Generate artifacts; verify each subagent file has YAML frontmatter
(`name`, `description`, `tools`) and a system prompt referencing `.claude/rules/`.

**Acceptance Scenarios**:

1. **Given** any context, **When** the adapter runs, **Then** it emits
   `.claude/agents/code-reviewer.md` and `.claude/agents/spec-writer.md`.
2. **Given** `code-reviewer`, **Then** its `tools` list is read-only (no `Edit` / `Write`).
3. **Given** `spec-writer`, **Then** its prompt references `specs/spec-template.md`.

---

### Edge Cases

- **Empty rules / minimal context**: all 15 files are still generated with valid structure.
- **Local edits to `.claude/settings.json`**: handled by the existing SPEC-007 3-way file sync
  (local-only edits are preserved; conflicts produce `.incoming` / `.bak`). Key-level JSON merge
  is out of scope.
- **Path collisions**: `.claude/` paths are unique to the `claude` adapter; `detect_path_conflicts`
  must report none for all 5 agents together.
- **`ai list agents`**: `STANDARD_AGENTS` metadata for `claude` must match `ClaudeAdapter.target_files`.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: `ClaudeAdapter.generate()` MUST emit `CLAUDE.md`, `.claude/settings.json`,
  `.claude/rules/{domain}.md` (8), `.claude/skills/{id}/SKILL.md` (per supporting skill), and
  `.claude/agents/{name}.md` (2).
- **FR-002**: `ClaudeAdapter.target_files` MUST list exactly the paths emitted by `generate()`.
- **FR-003**: `CLAUDE.md` MUST NOT inline rule bodies; it MUST index the generated files.
- **FR-004**: `.claude/settings.json` MUST be deterministic, valid JSON, and encode the
  allow / ask / deny lists of User Story 2.
- **FR-005**: `SkillDefinition` MUST gain an `instructions` field (Markdown body, default `""`)
  so skills carry real content; all 3 standard skills MUST define non-empty instructions.
- **FR-006**: Subagent definitions MUST live in code as typed data (name, description, tools,
  prompt), not ad-hoc strings scattered in the adapter.
- **FR-007**: `STANDARD_AGENTS["claude"].target_files` MUST equal `ClaudeAdapter().target_files`.
- **FR-008**: `ai init` and `ai sync` MUST write and track all new files without changes to their
  engines (adapter contract unchanged).

### Out of Scope

- Hooks in `settings.json`.
- Key-level JSON merging during `ai sync`.
- Path-scoped rule frontmatter (`paths:`); all rules load unconditionally.
- Slash commands under `.claude/commands/` (superseded by skills).
- Profile-specific `allow` entries (e.g. `uv run pytest`).

### Key Entities

- **`ClaudeSubagent`**: name, description, tools, prompt. Rendered to `.claude/agents/{name}.md`.
- **`SkillDefinition.instructions`**: Markdown body rendered under SKILL.md frontmatter.

---

## Success Criteria *(mandatory)*

- **SC-001**: `ClaudeAdapter.generate()` returns 15 artifacts with no raw template tags.
- **SC-002**: Generation is deterministic (identical hashes across two runs).
- **SC-003**: `ai init --agents claude` on an empty directory creates `.claude/` with all files
  and records them in `.ai/sync-manifest.json`; a following `ai sync --check` reports in sync.
- **SC-004**: Existing test suite stays green; ruff and mypy strict pass.

---

## Assumptions

- Claude Code auto-loads `.claude/rules/*.md` as project memory, discovers skills in
  `.claude/skills/<name>/SKILL.md`, and subagents in `.claude/agents/<name>.md`.
- Skills come from `STANDARD_SKILLS` directly, not from `AdapterContext` (skills are not
  profile-dependent today). Keeps `target_files` static.
- Commit/push go in `ask`, not `deny`, because the rule is "not without explicit instruction";
  `deny` would block the user's own explicit requests.
