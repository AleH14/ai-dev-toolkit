<!--
SYNC IMPACT REPORT
- Version Change: 0.0.0 (Template Scaffold) → 1.0.0 (Ratified Constitution)
- Added Principles:
  1. Cross-Platform Parity (MUST)
  2. Modular Architecture & Loose Coupling (MUST)
  3. Agent-Agnostic Canonical Core (MUST)
  4. Specification-Driven Development (MUST)
  5. Deterministic Configuration & Non-Destructive Templating (MUST)
  6. Predictable Developer Experience (MUST)
  7. Strict Security & Secret Hygiene (MUST)
  8. Comprehensive Cross-Platform Testing & Quality Assurance (MUST)
  9. Controlled Version Control & Git Hygiene (MUST)
  10. Living Documentation & Accurate Project Status (MUST)
- Added Sections:
  - Architectural Boundaries & Subsystems (7 Distinct Tiers)
  - Technology Stack Baseline & Evolution Criteria
  - Development Constraints & Forbidden Anti-Patterns
  - Governance & Amendment Procedure
- Removed Sections:
  - All template placeholders ([PROJECT_NAME], [PRINCIPLE_*], etc.) replaced with concrete governance content.
- Deferred Items / Open Decisions:
  - Minimum supported Python version (recommended: Python >= 3.11).
  - Agent adapter loading model: static in-tree adapters vs. dynamic entry-point plugins.
  - Initial MVP agent target list (e.g., Antigravity, Claude Code, GitHub Copilot / Cursor).
-->

# AI Dev Toolkit Constitution

## Core Principles

### 1. Cross-Platform Parity (MUST)
- Windows, Linux, and macOS MUST be treated as first-class supported platforms with identical core capabilities.
- The core engine and CLI MUST NOT incorporate platform-specific assumptions (e.g., path separators, line endings, casing sensitivity, or platform-specific shells).
- Filesystem paths, process execution, and application state paths MUST rely on Python standard library abstractions (`pathlib.Path`, `os`, `subprocess`) and `platformdirs`.
- Platform-dependent logic (e.g., executable discovery, shell execution nuances) MUST be isolated within dedicated environment detection modules.
- Every release and PR validation pipeline MUST pass automated testing across Windows, Linux, and macOS environments.
- *Rationale*: Developer environments are diverse. A developer toolkit that fails or behaves inconsistently across operating systems disrupts developer workflow and erodes trust.

### 2. Modular Architecture & Loose Coupling (MUST)
- The architecture MUST strictly isolate business logic, command-line interfaces, configuration management, environment discovery, and agent adapters into decoupled modules.
- New agent formats, framework profiles, and developer tools MUST be addable without modifying core workflow orchestration.
- Abstractions MUST be introduced only when justified by existing concrete implementations; premature generalization and speculative indirection are strictly prohibited.
- Modules MUST communicate via explicit, typed interfaces and data models (using Pydantic), avoiding hidden shared state or direct circular dependencies.
- *Rationale*: Clean separation of concerns allows the toolkit to evolve independently of the rapidly shifting AI agent ecosystem while remaining maintainable and debuggable.

### 3. Agent-Agnostic Canonical Core (MUST)
- The toolkit MUST maintain a single, canonical, agent-agnostic source of truth for reusable instructions, rules, skills, and templates.
- Agent-specific configuration files (e.g., Cursor rules, Claude instructions, Copilot configurations, Antigravity skills) MUST be generated or synchronized via dedicated adapter components.
- Shared engineering rules and guidelines MUST NOT be duplicated across disparate agent formats; adapters derive target configurations from the canonical core.
- Adapters MUST respect and leverage native capabilities, limitations, and formatting conventions of each target agent rather than enforcing a lossy lowest common denominator.
- *Rationale*: Developers frequently switch or combine coding agents. Duplicating rules across agent silos causes drift, inconsistency, and cognitive overhead.

### 4. Specification-Driven Development (MUST)
- Non-trivial features, architectural refactors, and schema changes MUST be preceded by an approved specification detailing objectives, scope, user stories, requirements, constraints, and acceptance criteria.
- Implementation plans MUST maintain explicit traceability back to approved requirements.
- Code changes MUST NOT implement unrequested functionality or expand scope without an explicit specification amendment.
- Every pull request and code contribution MUST reference its governing specification or issue.
- *Rationale*: Unanchored development leads to feature bloat, architectural fragmentation, and misaligned agent modifications. Rigorous specification ensures clear intent and verifiable outcomes.

### 5. Deterministic Configuration & Non-Destructive Templating (MUST)
- Global agent rules, reusable base templates, and project-specific instructions MUST be strictly decoupled in storage and evaluation.
- All configuration files, template schemas, and manifest files MUST be strictly validated with Pydantic, providing actionable, human-readable error messages on validation failure.
- File generation, templating, and synchronization operations MUST NEVER silently overwrite or erase user modifications.
- Conflict detection MUST warn the user and require explicit confirmation, interactive diff resolution, or safe side-by-side output before modifying existing files.
- *Rationale*: Developer instructions and local customizations are valuable intellectual property. Silent overwrites destroy user trust and cause irreversible configuration loss.

### 6. Predictable Developer Experience (MUST)
- CLI commands MUST be self-describing, intuitive, and consistent across commands (consistent flag naming, standardized help output, and predictable exit codes).
- The CLI MUST support both human-friendly formatted terminal output and machine-readable structured output (e.g., JSON) where diagnostic or programmatic consumption is needed.
- Destructive operations (such as resetting templates, purging cache, or modifying files) MUST require explicit confirmation flags (e.g., `--yes` or `--force`) or user prompts.
- Initialization of new projects MUST be lightweight, offering sensible defaults that minimize required boilerplate configuration.
- *Rationale*: The toolkit's primary objective is developer productivity. An erratic, opaque, or noisy tool adds friction instead of removing it.

### 7. Strict Security & Secret Hygiene (MUST)
- The toolkit, templates, and generated project files MUST NEVER store, commit, or expose API keys, credentials, private tokens, or proprietary secrets.
- Environment diagnostics and log output MUST actively redact known secret patterns and sensitive environment variables.
- External templates, user-supplied rules, and third-party skills MUST be treated as untrusted input; path traversal and arbitrary code execution vulnerabilities MUST be defended against.
- File system mutations MUST operate under the principle of least privilege, restricted to designated project directories and standardized user configuration paths.
- *Rationale*: Development tools interact with sensitive agent configurations and repository credentials. Security breaches or token leakage could compromise entire infrastructure environments.

### 8. Comprehensive Cross-Platform Testing & Quality Assurance (MUST)
- Core orchestration, configuration parsing, template rendering, and adapter logic MUST maintain high unit test coverage with deterministic, hermetic tests.
- Workflows (initialization, detection, synchronization, adapter rendering) MUST be covered by integration tests that run against realistic mock project structures.
- Tests MUST be executed across the matrix of supported operating systems (Linux, Windows, macOS) in automated CI.
- Flaky tests, tests relying on non-deterministic external networks, and tests making uncontained filesystem modifications are prohibited.
- A feature MUST NOT be considered complete or merged without automated test coverage.
- *Rationale*: Software development infrastructure must be reliable. If the development toolkit breaks, it halts the developer's entire delivery pipeline.

### 9. Controlled Version Control & Git Hygiene (MUST)
- All commit messages MUST strictly follow the Conventional Commits specification (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`).
- Changesets MUST be focused, atomic, and traceable to specific tasks or issue numbers.
- Automated agents and background scripts MUST NEVER create git commits, push branches, or open pull requests without explicit user initiation or interactive confirmation.
- Configuration schemas, template formats, and adapter outputs MUST maintain documented versioning and explicit backward-compatibility migration strategies.
- *Rationale*: Automated or uncoordinated git modifications create repository pollution, merge conflicts, and potential deployment accidents.

### 10. Living Documentation & Accurate Project Status (MUST)
- Documentation, CLI help strings, schema definitions, and agent usage examples MUST be updated in the same change as the code they describe.
- Documentation MUST clearly and honestly distinguish between implemented, functional features and planned, experimental, or roadmap items.
- Documentation MUST favor reproducible, copy-pasteable examples and concrete configurations over abstract, discursive prose.
- *Rationale*: Outdated documentation in a developer toolkit causes confusion and compounds errors across all projects that rely upon it.

---

## Architectural Boundaries & Subsystems

To preserve modularity and prevent tight coupling, AI Dev Toolkit enforces strict architectural boundaries among seven distinct subsystems:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        1. CLI Interface (Typer)                        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ invokes
┌───────────────────────────────────▼────────────────────────────────────┐
│                      2. Core Orchestration Engine                      │
└──────┬────────────────────────────┬────────────────────────────┬───────┘
       │ delegates                  │ coordinates                │ applies
┌──────▼────────────────────┐ ┌─────▼────────────────────┐ ┌─────▼───────┐
│ 3. Config & Templates     │ │ 4. Environment Discovery │ │ 5. Adapters │
│ (Pydantic, YAML, Jinja2)  │ │ (Tools, Runtimes, Dirs)  │ │ (Agents)    │
└───────────────────────────┘ └──────────────────────────┘ └─────────────┘
       │ loads                                                   │ binds
┌──────▼─────────────────────────────────────────────────────────▼───────┐
│                6. Reusable Skills, Workflows & Profiles                │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ targets
┌───────────────────────────────────▼────────────────────────────────────┐
│             7. Project Initialization & Sync Targets (Disk)            │
└────────────────────────────────────────────────────────────────────────┘
```

1. **CLI Interface (`cli/`)**:
   - Built with **Typer**.
   - Responsible solely for argument parsing, user interaction, command dispatching, terminal formatting, and error exit codes.
   - MUST NOT contain business logic, direct file manipulation, or template rendering.

2. **Core Orchestration Engine (`core/`)**:
   - Encapsulates high-level application workflows: project initialization, synchronization, profile switching, and diagnostic aggregation.
   - Orchestrates between templates, detection, and adapters via typed interfaces.

3. **Configuration & Template Management (`config/`, `templates/`)**:
   - Manages configuration discovery, serialization, validation, and Jinja2 rendering.
   - Built with **Pydantic**, **PyYAML**, and **Jinja2**.
   - Enforces immutability of source templates and safe non-destructive merges.

4. **Environment & Tool Detection (`detect/`)**:
   - Discovers installed developer tools, language runtimes (e.g., Python, Node, Rust), package managers, Git status, and IDE extensions.
   - Isolates platform-specific detection commands and paths using standard library abstractions and `platformdirs`.

5. **Agent Adapters (`adapters/`)**:
   - Translates canonical rules and templates into agent-specific configuration formats (e.g., Antigravity, Cursor, Copilot, Claude Code, Codex).
   - Each adapter MUST be isolated in its own submodule without dependencies on peer adapters.

6. **Reusable Skills & Workflows (`skills/`, `workflows/`, `profiles/`)**:
   - Provides technology-specific rulesets (e.g., Python/FastAPI, TypeScript/React) and repeatable agent tasks.
   - Stored in declarative, version-controlled canonical formats.

7. **Project Initialization & Synchronization (`sync/`, `init/`)**:
   - Applies validated configurations to local target directories.
   - Implements atomic writes, backup generation, and interactive conflict resolution.

---

## Technology Stack Baseline & Evolution Criteria

### Approved Core Baseline
- **Runtime**: Python (>= 3.11 recommended).
- **Package & Environment Management**: `uv`.
- **CLI Framework**: `Typer`.
- **Data Modeling & Validation**: `Pydantic` (v2).
- **Configuration Parsing**: `PyYAML`.
- **Template Engine**: `Jinja2`.
- **System Directory Resolution**: `platformdirs`.
- **Testing Framework**: `pytest`.
- **Continuous Integration**: `GitHub Actions` (multi-OS matrix: Ubuntu, Windows, macOS).

### Technology Evolution & Adoption Criteria
- Changes to the technology baseline or introduction of new core dependencies MUST be justified by:
  1. An explicit problem statement documenting why the current stack is insufficient.
  2. Evaluation of cross-platform compatibility, maintenance health, and dependency footprint.
  3. A formal amendment to this Constitution ratified prior to dependency introduction.

---

## Development Constraints & Forbidden Anti-Patterns

Contributors and AI agents MUST abide by the following strict engineering constraints:

- **No Overengineering**: Solve the concrete requirement at hand. Do not construct speculative layers of abstraction, dynamic meta-programming, or plugin registries until multiple concrete consumers demand them.
- **No Unapproved Dependencies**: Every external library introduces supply-chain risk and maintenance debt. Standard library solutions MUST be preferred where practical.
- **No Platform Leakage**: Hardcoded path separators (`/` or `\`), bash-only or cmd-only invocations in core logic, and OS-specific casing assumptions are strictly forbidden.
- **No Agent Leaks in Core**: Never reference agent-specific terms, files, or flags inside the core engine. All agent idiosyncrasies belong exclusively inside `adapters/`.
- **No Silent Destruction**: Any operation that mutates, replaces, or deletes user files MUST have non-destructive defaults (e.g., diff prompt, dry-run mode, backup creation).
- **No Spec-Free Features**: Code must not be written on speculation. All major behaviors must trace to an active specification.
- **No Unauthorized Git Mutations**: Agents and automated commands must never execute `git commit`, `git push`, or create remote PRs without direct user command.

---

## Governance & Amendment Procedure

1. **Constitutional Precedence**:
   - This Constitution is the supreme engineering authority for AI Dev Toolkit.
   - In case of conflict between a feature specification, implementation plan, PR review, or agent prompt and this Constitution, this Constitution MUST prevail.

2. **Amendment Evaluation & Thresholds**:
   - Any proposed amendment to this document MUST be submitted as an explicit Constitutional Amendment Proposal with:
     - Documented technical rationale and real-world friction logs.
     - Impact analysis on existing projects, adapters, and supported platforms.
     - Proposed migration strategy for existing configurations.
   - Amendments require explicit human approval and ratification before merging.

3. **Semantic Versioning Policy**:
   - **MAJOR (X.0.0)**: Removal or fundamental redefinition of core principles, breaking changes to architectural boundaries, or changes to the governance process.
   - **MINOR (1.X.0)**: Addition of new principles, introduction of new architectural subsystems, or material expansion of development constraints.
   - **PATCH (1.0.X)**: Wording clarifications, typo corrections, cross-reference adjustments, and non-semantic formatting updates.

4. **Compliance & Verification**:
   - Every Spec Kit cycle (`/speckit-plan`, `/speckit-tasks`, `/speckit-implement`, `/speckit-analyze`) MUST verify compliance against the principles defined herein.
   - Violations flagged during analysis are classified as **CRITICAL** blockers.

---

## Amendment History

| Version | Date       | Author                              | Summary of Changes                                                |
|:--------|:-----------|:------------------------------------|:------------------------------------------------------------------|
| 1.0.0   | 2026-11-07 | Principal Architect & Engineering Team | Initial ratification of the AI Dev Toolkit Project Constitution. |

---

**Version**: 1.0.0 | **Ratified**: 2026-11-07 | **Last Amended**: 2026-11-07

