# Feature Specification: Canonical Rules, Profiles & Template Engine

**Feature Branch**: `004-rules-templates-profiles`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "Canonical Rules, Profiles and Template Engine (SPEC-004)"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Sections 4.3, 4.4, 4.6, 6)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md) (Principles 2, 3, 5, 10)  
**Preceding Features**: [`SPEC-002`](../002-project-foundation), [`SPEC-003`](../003-environment-doctor)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Composable Technology Profiles & Canonical Rules Engine (Priority: P1) 🎯 MVP

As a developer configuring projects for AI coding agents, I need a unified, canonical library of engineering rules organized into standardized domains, alongside composable technology profiles (Python, Node.js, Docker, Cloud, Machine Learning), so that I can define project standards once without duplicating rules across individual agent instruction files.

**Why this priority**: Serves as the central repository of truth for the entire toolkit. Agent adapters (`SPEC-005`) and project initialization (`SPEC-006`) depend directly on resolving canonical rules and composable profiles.

**Independent Test**: Programmatically resolve a composite profile (e.g., Python + Docker); verify that rule dependencies, required tools, and default templates are merged cleanly without duplicates or conflicting directives.

**Acceptance Scenarios**:

1. **Given** 8 standardized rule domains (`core`, `standards`, `git`, `security`, `testing`, `documentation`, `communication`, `agent_behavior`), **When** querying rules, **Then** all rules are loaded as typed models with tags, domain categories, and non-empty content.
2. **Given** multiple selected technology profiles (e.g., `python` and `docker`), **When** composed together, **Then** the resolver deduplicates overlapping rules, combines tool requirements, and produces a cohesive merged profile.
3. **Given** an invalid or contradictory rule combination, **When** evaluated, **Then** the collision detector warns the user and prevents conflicting directives from reaching agent instructions.

---

### User Story 2 - Deterministic Jinja2 Template Rendering & Context Injection (Priority: P2)

As a developer or agent bootstrapping a repository, I need a sandboxed Jinja2 template rendering engine that injects project context (name, runtimes, active profiles, selected agents) into canonical documentation blueprints (`AGENTS.md`, `SPEC.md`, `PLAN.md`, `ARCHITECTURE.md`, `TASK.md`, `README.md`) so that generated files are accurate and customized.

**Why this priority**: Documentation blueprints standardize communication between human engineers and autonomous agents, guaranteeing that all projects share consistent specification structures.

**Independent Test**: Render `AGENTS.md.j2` and `README.md.j2` with a sample project context dictionary; verify that all variables interpolate correctly and no un-rendered Jinja tags (`{{ ... }}`) remain in the output.

**Acceptance Scenarios**:

1. **Given** canonical Jinja2 templates, **When** rendered with project context (project name, language versions, active agents), **Then** the engine outputs deterministic, valid Markdown files without placeholder artifacts.
2. **Given** a user-defined custom template directory in configuration, **When** rendering a template, **Then** the custom template overrides the built-in template cleanly without modifying source files.
3. **Given** malformed template syntax, **When** rendered, **Then** the template engine raises a descriptive syntax error pinpointing the offending line number.

---

### User Story 3 - Resource Discovery & Query CLI (`ai list`) (Priority: P3)

As a developer or automation tool, I need a CLI command (`ai list {profiles|rules|skills|agents}`) so that I can inspect all available profiles, active rules, procedural skills, and supported agent adapters in human-readable tables or machine-readable JSON.

**Why this priority**: Enables interactive discovery for developers and programmatic inspection for tooling and CI/CD pipelines.

**Independent Test**: Execute `ai list profiles`, `ai list rules`, `ai list skills`, and `ai list agents` with and without `--json`; verify valid table formatting and schema-compliant JSON outputs.

**Acceptance Scenarios**:

1. **Given** the command `ai list profiles`, **When** executed, **Then** all 5 composable profiles (Python, Node.js, Docker, Cloud, Machine Learning) are displayed with descriptions, bundled tools, and rule counts.
2. **Given** the command `ai list rules --domain git`, **When** executed, **Then** only rules belonging to the `git` domain are displayed.
3. **Given** the `--json` option, **When** querying any category, **Then** the CLI emits a clean JSON array of resource definitions.

---

### Edge Cases

- **Missing Template Context Variables**: How does the template engine respond if a required context variable is omitted during rendering? The engine operates with strict undefined variable checks, raising a clear error identifying the missing variable rather than silently outputting blank strings.
- **Deep Profile Inheritance Loops**: How does the profile resolver handle circular profile extensions (e.g., Profile A extends B, B extends A)? The resolver validates the dependency graph for cycles before resolution and raises a `ProfileCycleError` if a circular loop is detected.
- **Custom Template Path Precedence**: What happens if a custom template directory does not contain an requested template? The engine falls back seamlessly to the built-in canonical template.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST implement a modular rules engine in `src/ai_dev_toolkit/rules/` supporting 8 canonical domains: `core`, `standards`, `git`, `security`, `testing`, `documentation`, `communication`, `agent_behavior`.
- **FR-002**: The rules engine MUST provide a registry of core declarative engineering guidelines (Conventional Commits, Test-Driven Development, Least Privilege, Cross-Platform path hygiene).
- **FR-003**: The system MUST implement a profile engine in `src/ai_dev_toolkit/profiles/` supporting 5 composable profiles: `python`, `node`, `docker`, `cloud`, and `ml`.
- **FR-004**: The profile engine MUST support composition, merging rule IDs, required tools, and default templates across multiple profiles without duplicates or circular dependency errors.
- **FR-005**: The system MUST implement a Jinja2 template engine in `src/ai_dev_toolkit/templates/` maintaining canonical blueprints: `AGENTS.md.j2`, `SPEC.md.j2`, `PLAN.md.j2`, `ARCHITECTURE.md.j2`, `TASK.md.j2`, `README.md.j2`.
- **FR-006**: The template engine MUST support template inheritance and custom user template directories resolved via `ToolkitConfig.custom_template_dirs`.
- **FR-007**: The CLI MUST implement `ai list {profiles|rules|skills|agents}` supporting category selection, optional domain/tag filtering, and `--json` machine-readable output.
- **FR-008**: The package MUST include automated tests verifying rule loading, profile composition, cycle detection, template rendering, and CLI list commands.

### Key Entities

- **`Rule`**: Declarative engineering guideline with ID, domain, title, markdown content, tags, and version.
- **`TechnologyProfile`**: Composable ecosystem bundle declaring extended profiles, included rules, required tools, default templates, and suggested skills.
- **`Template`**: Jinja2 blueprint with target relative destination path and required variable list.
- **`SkillDefinition`**: Procedural agent capability metadata (id, name, description, compatibility).

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Template rendering for any canonical blueprint executes in under 50 milliseconds.
- **SC-002**: Profile composition of 3 simultaneous profiles (e.g., Python + Docker + Cloud) results in 0 duplicate rule IDs or tool requirements.
- **SC-003**: 100% of canonical templates render cleanly with default context and contain 0 un-rendered Jinja syntax markers (`{{` or `{%`).
- **SC-004**: `ai list {profiles|rules|skills|agents} --json` returns 100% valid JSON matching the respective entity schemas.
- **SC-005**: Circular profile extensions are intercepted and rejected with a cycle detection error before execution.

---

## Assumptions

- Jinja2 version `>= 3.1` is available in the virtual environment.
- Canonical templates are bundled inside the Python package under `src/ai_dev_toolkit/templates/blueprints/` and discoverable via package resources or relative paths.
- Procedural skills metadata can be queried via `ai list skills` using standard skill definitions.
