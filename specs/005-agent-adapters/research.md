# Phase 0 Research: AI Agent Integration Adapters (SPEC-005)

**Feature**: AI Agent Integration Adapters (SPEC-005)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. Adapter Abstraction & Contract Interface

### Decision
Implement `BaseAgentAdapter` as an abstract base class in `ai_dev_toolkit.adapters.base`:
- `id: str` (e.g. `"copilot"`, `"claude"`, `"codex"`, `"antigravity"`, `"devin"`)
- `display_name: str`
- `description: str`
- `target_files: list[Path]` (relative target file paths declared by the adapter)
- `generate(context: AdapterContext) -> list[AgentOutputArtifact]`

Each `AgentOutputArtifact` is an immutable Pydantic model:
- `target_path: Path` (relative destination path)
- `content: str` (rendered text)
- `description: str` (file purpose)
- `content_hash: str` (SHA-256 checksum for synchronization tracking)

### Rationale
- Pure functional transformation: adapters do not perform disk writes directly.
- Enables safe dry-runs, checksum calculation, and conflict analysis before disk mutation.
- Allows `SPEC-006` (`ai init`) and `SPEC-007` (`ai sync`) to manage filesystem I/O, backup creation, and user confirmation non-destructively.

---

## 2. Multi-Agent Ecosystem Format & Target Path Mapping

### Decision
Standardize native target paths and formatting for all 5 target agents:

1. **GitHub Copilot (`copilot`)**:
   - **Target**: `.github/copilot-instructions.md`
   - **Structure**: Markdown format structured with repository overview, active technology stack, verified commands, canonical rules organized by domain, and path hygiene directives.

2. **Claude Code (`claude`)**:
   - **Target**: `CLAUDE.md`
   - **Structure**: Concise markdown format prioritizing high-density command recipes (build, test, lint), coding conventions, and explicit behavioral boundaries (e.g. "Do not commit or push without explicit approval").

3. **OpenAI Codex (`codex`)**:
   - **Target**: `.codex/instructions.md`
   - **Structure**: Declarative system guidance, architectural boundaries, and environmental runtime requirements.

4. **Google Antigravity (`antigravity`)**:
   - **Target**: `.agent/rules/*.md` and `AGENTS.md`
   - **Structure**: Partitioned domain rule files (e.g. `.agent/rules/core.md`, `.agent/rules/git.md`, `.agent/rules/security.md`, `.agent/rules/testing.md`) formatted with rule tags and directives, plus repository-level `AGENTS.md` operational guidelines.

5. **Cognition Devin (`devin`)**:
   - **Target**: `.devin/instructions.md`
   - **Structure**: Playbook instructions containing environment initialization commands, verification steps, technology boundaries, and procedural testing practices.

### Rationale
- Strictly adheres to each agent's native directory and file discovery conventions.
- Quarantines agent idiosyncrasies within adapter implementations, keeping canonical rules and profiles completely agent-agnostic (Constitution Principle 3).

---

## 3. Template vs. Programmatic Rendering

### Decision
Adapters will utilize internal Jinja2 templates or dedicated formatters leveraging the `TemplateEngine` from `SPEC-004`:
- Adapters leverage canonical rules from `RulesRegistry` and profiles from `ProfileRegistry`.
- Formatting helper utilities ensure consistent markdown headers, bullet points, and code spans across all agent outputs.
- Sub-15ms rendering execution achieved via in-memory template evaluation.

### Rationale
- Guarantees zero syntax errors or unescaped variables.
- Enables easy maintenance and clean diffs when agent instruction formats evolve.

---

## 4. Adapter Registry & Collision Detection

### Decision
Implement `AdapterRegistry` in `ai_dev_toolkit.adapters.registry`:
- Maintains a registry of available adapter classes.
- Instantiates adapters on demand or queries metadata (`AgentDefinition`).
- Validates requested agent identifiers.
- Implements `detect_path_conflicts(agent_ids: list[str]) -> list[str]` to ensure no two selected adapters target the same file path.

### Rationale
- Completely decouples agent adapters from the CLI.
- Extensible: new adapters can be added by implementing `BaseAgentAdapter` and registering with `AdapterRegistry` without touching any core logic.

