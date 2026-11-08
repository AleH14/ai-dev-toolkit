# Phase 0 Research: Canonical Rules, Profiles & Template Engine (SPEC-004)

**Feature**: Canonical Rules, Profiles & Template Engine (SPEC-004)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. Canonical Rules Modeling & Storage

### Decision
Store declarative rules as typed `Rule` models within `ai_dev_toolkit.rules.definitions`, organized into 8 standardized domains:
- `core`: Foundational agent behavior, scope adherence, non-destructive defaults.
- `standards`: Clean architecture, modularity, single-responsibility principle.
- `git`: Conventional Commits, atomic commits, branch hygiene.
- `security`: Secret avoidance, input sanitization, least privilege.
- `testing`: Test-first principles, coverage gates, deterministic hermetic tests.
- `documentation`: Living documentation, accurate status, practical copy-pasteable examples.
- `communication`: Conciseness, transparency on assumptions, RFC 2119 keyword precision.
- `agent_behavior`: Boundaries for autonomous coding agents (never commit without consent).

### Rationale
- Declarative in-code data models provide instant, zero-IO loading and compile-time type validation via Pydantic v2.
- Rules can be tagged (e.g. `["python", "ci", "security"]`) and filtered dynamically by domain or tags.
- Adapters in SPEC-005 can consume these canonical rules directly and translate them into agent-specific target syntax without re-parsing files.

---

## 2. Profile Composition & Cycle Detection Algorithm

### Decision
Implement `resolve_profile_composition(profile_ids: list[str], registry: dict[str, TechnologyProfile]) -> MergedProfile`:
1. Use Depth-First Search (DFS) with a recursion stack to traverse `extends` chains.
2. Track `visited` and `in_progress` sets to detect circular inheritance (raising `ProfileCycleError`).
3. Aggregate attributes using order-preserving deduplication:
   - `rules`: Union of all `included_rules`
   - `tools`: Union of all `required_tools`
   - `templates`: Union of all `default_templates`
   - `skills`: Union of all `suggested_skills`

```python
def resolve_composite_profiles(profile_ids: list[str], registry: dict[str, TechnologyProfile]) -> MergedProfile:
    # 1. Topological expansion
    resolved_order: list[TechnologyProfile] = []
    visited: set[str] = set()
    visiting: set[str] = set()

    def visit(pid: str) -> None:
        if pid in visiting:
            raise ProfileCycleError(f"Circular dependency detected in profile: '{pid}'")
        if pid not in visited:
            visiting.add(pid)
            if pid not in registry:
                raise KeyError(f"Unknown profile: '{pid}'")
            profile = registry[pid]
            for ext in profile.extends:
                visit(ext)
            visiting.remove(pid)
            visited.add(pid)
            resolved_order.append(profile)

    for pid in profile_ids:
        visit(pid)

    # 2. Merge sets maintaining order
    ...
```

### Rationale
- Completely prevents infinite loops when users or profiles declare mutual inheritance.
- Deterministic ordering: base profile rules are evaluated before child profile rules.
- Enables clean multi-stack composition (e.g., `python` + `docker` + `cloud`).

---

## 3. Sandboxed Jinja2 Template Engine

### Decision
Implement `TemplateEngine` in `ai_dev_toolkit.templates.engine` utilizing Jinja2 with:
1. `StrictUndefined`: Any missing context variable raises `jinja2.UndefinedError` immediately rather than silently rendering empty text.
2. `ChoiceLoader`: Combines `FileSystemLoader` for user-defined custom directories with a fallback `FileSystemLoader` targeting package blueprint templates in `src/ai_dev_toolkit/templates/blueprints/`.
3. Deterministic context:
   - `project_name`: str
   - `profiles`: list of profile names
   - `tools`: list of tool names
   - `agents`: list of agent names
   - `rules`: list of resolved rule objects
   - `system`: host OS metadata

### Rationale
- Custom template directories allow enterprise teams or users to override specific templates (e.g. `AGENTS.md.j2`) while falling back to built-ins for others.
- Strict variable evaluation catches typos in templates during development and testing.

---

## 4. `ai list` Query Architecture

### Decision
Implement `ai list {profiles|rules|skills|agents}`:
- `profiles`: Renders table of name, description, required tools, rule counts, and parent extensions.
- `rules`: Renders table of rule ID, domain, title, and tags (supports `--domain` filter).
- `skills`: Renders table of skill ID, display name, and workflow summary.
- `agents`: Renders table of supported agent adapters (OpenAI Codex, GitHub Copilot, Claude Code).
- `--json`: Emits structured JSON array matching each entity's Pydantic model.

