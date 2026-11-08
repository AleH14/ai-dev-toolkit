# Master System Specification: AI Dev Toolkit

**Document ID**: `SYS-SPEC-001`  
**Status**: Ratified / Baseline  
**Version**: `1.0.0`  
**Ratified Date**: `2026-11-07`  
**Governing Document**: [`.specify/memory/constitution.md`](../../memory/constitution.md)  
**Authors**: Principal Software Architect & Systems Engineering Team  

---

## Table of Contents

1. [Executive Overview](#1-executive-overview)
2. [System Context and Boundaries](#2-system-context-and-boundaries)
3. [Architectural Principles & Non-Negotiables](#3-architectural-principles--non-negotiables)
4. [Subsystem Decomposition & Component Responsibilities](#4-subsystem-decomposition--component-responsibilities)
5. [Configuration & Inheritance Model](#5-configuration--inheritance-model)
6. [Canonical Resource Model & Storage Architecture](#6-canonical-resource-model--storage-architecture)
7. [Conceptual Data & Metadata Model](#7-conceptual-data--metadata-model)
8. [End-to-End System Workflows](#8-end-to-end-system-workflows)
9. [Security and Safety Architecture](#9-security-and-safety-architecture)
10. [Cross-Platform Architecture & OS Abstractions](#10-cross-platform-architecture--os-abstractions)
11. [System Quality Attributes & Measurable Criteria](#11-system-quality-attributes--measurable-criteria)
12. [MVP Boundaries vs. Future Extensions](#12-mvp-boundaries-vs-future-extensions)
13. [Specification Decomposition Strategy & Roadmap](#13-specification-decomposition-strategy--roadmap)
14. [Open Architectural Decisions & Human Approval Items](#14-open-architectural-decisions--human-approval-items)

---

## 1. Executive Overview

### 1.1 Problem Statement
Modern software engineering increasingly relies on autonomous and semi-autonomous AI coding agents (such as OpenAI Codex, GitHub Copilot, Claude Code, and Antigravity). However, developer workflows remain severely fragmented:
- **Repetitive Configuration**: Engineering guidelines, testing gates, and security rules must be manually redefined across every repository.
- **Agent Silos**: Rules written for one agent format (e.g., Cursor `.cursorrules`, GitHub Copilot `.github/copilot-instructions.md`, Claude Code `CLAUDE.md`) do not translate to others, forcing engineers to duplicate maintenance or suffer configuration drift.
- **Environment Opacity**: Coding agents often fail or hallucinate when required toolchains (compilers, package managers, container runtimes, credentials) are missing, broken, or misconfigured.
- **Configuration Loss**: Updates to project templates or agent instructions frequently destroy localized team customizations through destructive overwrites.

### 1.2 System Purpose & Value Proposition
**AI Dev Toolkit** is a personal development infrastructure that acts as a cross-platform, agent-agnostic control plane. It enables developers and teams to:
1. Define engineering standards, agent instructions, project documentation templates, and procedural workflows once in a canonical, high-fidelity format.
2. Synchronize these rules into native agent configurations across multiple operating systems (Windows, Linux, macOS).
3. Diagnose and verify the operational readiness of the local development environment before delegating work to AI agents.
4. Safely initialize new and existing repositories with technology-specific profiles without clobbering project-specific customizations.

---

## 2. System Context and Boundaries

### 2.1 System Context Diagram

```mermaid
flowchart TD
    Dev["Developer (User)"]
    CLI["ai CLI (AI Dev Toolkit Engine)"]
    Env["Local Toolchain & Runtimes\n(git, gh, uv, python, node, docker)"]
    OS["Host OS\n(Windows / Linux / macOS)"]
    TargetRepo["Project Repositories\n(Codebases & Docs)"]
    
    subgraph Agents["Target AI Coding Agents"]
        Codex["OpenAI Codex"]
        Copilot["GitHub Copilot"]
        Claude["Claude Code"]
        FutureAgents["Future Agents (Antigravity, Cursor, etc.)"]
    end

    Dev -->|"Runs commands (ai init, ai doctor, ai sync)"| CLI
    CLI -->|"Discovers tools & runtimes"| Env
    CLI -->|"Resolves standard paths & permissions"| OS
    CLI -->|"Generates canonical docs & templates"| TargetRepo
    CLI -->|"Generates native instructions & configs"| Agents
    Agents -->|"Operate within"| TargetRepo
```

### 2.2 System Boundaries & Exclusions
- **In Scope**:
  - Command-line tool (`ai`) for developer environment diagnostics, project initialization, rule synchronization, and template management.
  - Canonical representations of engineering rules, documentation templates, agent skills, and tech profiles.
  - Native configuration generation for initial target agents: OpenAI Codex, GitHub Copilot, and Claude Code.
  - Safe, non-destructive file merges and drift detection.
- **Out of Scope (Explicitly Excluded from Core/MVP)**:
  - Running custom LLM inference, hosting neural networks, or proxying agent API calls.
  - Replacing the native AI agents or providing an IDE GUI wrapper.
  - Storing, escrowing, or managing user API keys or cloud credentials.
  - Autonomous git push operations or unprompted remote repository mutations.

---

## 3. Architectural Principles & Non-Negotiables

Governed by the ratified [AI Dev Toolkit Constitution](../../memory/constitution.md), the architecture enforces the following mandatory principles:

1. **Cross-Platform Parity (MUST)**: Windows, Linux, and macOS have identical core capabilities. Direct POSIX shell dependencies, hardcoded slash conventions (`/` or `\`), and platform-dependent assumptions in core business logic are strictly forbidden.
2. **Modular Architecture & Loose Coupling (MUST)**: Clear separation between CLI (`cli/`), core orchestration (`core/`), configuration (`config/`), environment detection (`detect/`), and agent adapters (`adapters/`).
3. **Agent-Agnostic Canonical Core (MUST)**: The internal repository of instructions and skills is the single source of truth. The core toolkit never imports or references agent-specific conventions.
4. **Deterministic & Non-Destructive Operations (MUST)**: File generation and sync operations must never silently overwrite or destroy user edits. Conflict detection, interactive diffs, and dry-run modes are mandatory.
5. **Security by Default & Least Privilege (MUST)**: Zero secrets in configs; active redaction of tokens during diagnostics; strict containment of filesystem operations to user-approved target trees.
6. **Simplicity Over Speculative Abstraction (MUST)**: Only build abstractions required by existing concrete requirements.

---

## 4. Subsystem Decomposition & Component Responsibilities

The system is decomposed into 7 decoupled layers operating under strict unidirectional dependency constraints:

```mermaid
flowchart TD
    subgraph Presentation["1. Presentation Tier"]
        CLI["CLI Interface (Typer)\nCommands: init, doctor, update, sync, list"]
    end

    subgraph Orchestration["2. Core Orchestration Tier"]
        Core["Core Orchestrator\n(ProjectInit, DoctorRunner, SyncManager)"]
    end

    subgraph Subsystems["3. Specialized Subsystem Tier"]
        ConfigMgr["Configuration & Schema Engine\n(Pydantic v2, PyYAML)"]
        DetectMgr["Environment Discovery Engine\n(Process, Tools, Auth Checkers)"]
        RulesMgr["Rules & Profiles Engine\n(Composable Profiles, Rule Resolvers)"]
        TemplateMgr["Template Engine\n(Jinja2, Non-Destructive Mergers)"]
        AdapterMgr["Agent Adapter Engine\n(Codex, Copilot, Claude Code)"]
    end

    subgraph Target["4. Target Storage & Execution Tier"]
        GlobalStorage["Global Storage (~/.config/ai-dev-toolkit)"]
        ProjectWorkspace["Local Project Workspace (.ai/ & Target Files)"]
    end

    CLI --> Core
    Core --> ConfigMgr
    Core --> DetectMgr
    Core --> RulesMgr
    Core --> TemplateMgr
    Core --> AdapterMgr
    ConfigMgr --> GlobalStorage
    TemplateMgr --> ProjectWorkspace
    AdapterMgr --> ProjectWorkspace
```

### 4.1 CLI Interface (`ai_dev_toolkit.cli`)
- **Technology**: Typer with Rich terminal rendering.
- **Responsibilities**:
  - Parse command-line flags and arguments.
  - Enforce input validation and standardized exit codes (`0` = Success, `1` = Operational Error, `2` = Validation/Usage Error, `130` = Interrupted by User).
  - Format output in both human-friendly rich text and machine-readable JSON (`--json`).
  - Request user confirmation for destructive or modifying operations unless overridden by `--yes` / `--force`.
  - Zero business logic: CLI commands delegate immediately to Core Orchestrators.
- **Primary Commands**:
  - `ai init`: Initializes a target project with selected profiles, templates, and agent configurations.
  - `ai doctor`: Evaluates the local environment, runtime tools, and authentication states.
  - `ai update`: Updates global canonical rules, templates, and profiles from distribution sources.
  - `ai sync`: Synchronizes canonical updates into an initialized project without clobbering user edits.
  - `ai list`: Displays available profiles, installed skills, configured agents, and active rules.
  - `ai --version`: Displays the installed toolkit version and platform architecture.

### 4.2 Configuration Management (`ai_dev_toolkit.config`)
- **Responsibilities**:
  - Load, validate, serialize, and migrate configuration files using **Pydantic v2** models.
  - Maintain a strict hierarchy of configuration precedence:
    1. CLI flags (highest priority)
    2. Environment variables (`AI_*`)
    3. Project configuration (`<project_root>/.ai/config.yaml`)
    4. Global user configuration (`<user_config_dir>/ai-dev-toolkit/config.yaml`)
    5. Built-in defaults (lowest priority)
  - Perform schema version checks and seamless migrations when upgrading between toolkit versions.

### 4.3 Rules Management (`ai_dev_toolkit.rules`)
- **Responsibilities**:
  - Organize reusable instructions into 8 standardized domains:
    - `core`: Fundamental agent behavioral guidelines and safety bounds.
    - `standards`: Language-agnostic code style, architectural hygiene, and modularity.
    - `git`: Conventional commits, branch naming, and atomic commit practices.
    - `security`: Secret avoidance, input sanitation, and least privilege.
    - `testing`: Test-first principles, coverage gates, and hermetic unit testing.
    - `documentation`: Synchronized markdown standards and API specifications.
    - `communication`: Conciseness, actionable answers, and transparency on assumptions.
    - `agent_behavior`: Rules specifically governing autonomous agent execution bounds.
  - Support composable rule tagging, category filtering, and collision detection to eliminate conflicting directives.

### 4.4 Templates Management (`ai_dev_toolkit.templates`)
- **Responsibilities**:
  - Maintain canonical Jinja2 templates for core project artifacts:
    - `AGENTS.md`: Canonical instruction manual ingested by developer agents.
    - `SPEC.md`: Feature and system specification baseline.
    - `PLAN.md`: Implementation architecture and execution roadmap.
    - `ARCHITECTURE.md`: High-level system topology and boundaries.
    - `TASK.md`: Granular work breakdown and task checklist.
    - `README.md`: Project summary, setup, and developer guidelines.
  - Render templates deterministically with context-injected metadata (project name, language runtimes, selected agents).
  - Support user-defined custom template directories with inheritance and block overrides.

### 4.5 Skills & Workflow Management (`ai_dev_toolkit.skills`)
- **Responsibilities**:
  - Maintain procedural AI agent workflows packaged as reusable skill units.
  - Package metadata (`skill.yaml`), prompt templates, and step-by-step guides.
  - Initial core skills:
    1. `project-init`: Procedural repo bootstrapping.
    2. `git-workflow`: Git hygiene and conventional commits.
    3. `sdd-workflow`: Specification-driven development cycle (`spec` -> `plan` -> `tasks` -> `implement`).
    4. `feature-dev`: Structured new feature delivery.
    5. `bug-investigation`: Root cause analysis and regression test creation.
    6. `code-review`: Quality gate review against constitutional principles.
    7. `doc-gen`: Automated sync of markdown docs with code.

### 4.6 Technology Profiles (`ai_dev_toolkit.profiles`)
- **Responsibilities**:
  - Provide domain-specific configurations for software ecosystems:
    - **Python**: `uv`, `pytest`, `ruff`, `mypy`, Python 3.11+ conventions.
    - **Node.js**: `npm`/`pnpm`, TypeScript, `eslint`, `vitest`/`jest`.
    - **Docker**: `Dockerfile`, `docker-compose.yml`, container security standards.
    - **Cloud**: AWS/GCP infrastructure best practices, Terraform guidelines.
    - **Machine Learning**: Model versioning, experiment reproducibility, PyTorch/HuggingFace patterns.
  - Support **profile composition**: multiple profiles can be blended together cleanly (e.g., Python + Docker + Cloud) without collisions.

### 4.7 Environment Discovery (`ai_dev_toolkit.detect`)
- **Responsibilities**:
  - Non-invasively inspect the local operating system to assess developer tool readiness.
  - Standardized 6-tier status classification:
    1. `NOT_INSTALLED`: Executable not found in system `PATH`.
    2. `INSTALLED`: Found on path, but cannot execute or version failed.
    3. `ACCESSIBLE`: Executable responds with valid version/help output.
    4. `AUTHENTICATED`: Valid login session confirmed (where applicable, e.g., `gh`, `aws`, `docker`).
    5. `OPERATIONAL`: End-to-end safe verification check succeeded.
    6. `INCONCLUSIVE`: Tool timed out or returned unexpected diagnostic output.
  - Target tools: Git, GitHub CLI (`gh`), Docker, Docker Compose, Python, Node.js, npm, uv, AWS CLI, Terraform.
  - **Security Guarantee**: Environment scanners MUST NEVER print or log raw auth tokens, private keys, or passwords.

### 4.8 Agent Integration Adapters (`ai_dev_toolkit.adapters`)
- **Responsibilities**:
  - Transform canonical rules, templates, and skills into target agent formats without polluting core logic.
  - Initial agent adapters:
    1. **OpenAI Codex**: Generates system instructions, project guidance, and playground context.
    2. **GitHub Copilot**: Generates `.github/copilot-instructions.md` with structured domain rules.
    3. **Claude Code**: Generates `CLAUDE.md` and project memory files.
  - Maintain parity with each agent's native file locations and capabilities.

### 4.9 Project Initialization Engine (`ai_dev_toolkit.init`)
- **Responsibilities**:
  - Executes the 11-step project initialization lifecycle (see Section 8.3).
  - Maintains idempotency: running `ai init` multiple times on the same directory is completely safe and detects unchanged files.
  - Generates `.ai/sync-manifest.json` tracking checksums, origins, and file ownership.

### 4.10 Synchronization & Update Engine (`ai_dev_toolkit.sync`)
- **Responsibilities**:
  - Reconcile central template/rule updates against existing projects.
  - Uses 3-way checksum comparison:
    - Base template hash (at time of initialization)
    - Current local file hash
    - Updated upstream template hash
  - If the local file was unmodified by the user: cleanly apply the update.
  - If the local file was modified by the user and template changed: flag a merge conflict, present an interactive diff, and offer options:
    - Keep user version
    - Overwrite with updated template (saving a `.bak` copy)
    - Generate side-by-side `.new` file for manual review

### 4.11 Diagnostics & Reporting Engine (`ai_dev_toolkit.report`)
- **Responsibilities**:
  - Format status reports, initialization summaries, diagnostic health checks, and error messages.
  - Output consistent tables, checklists, and next-action recommendations.

---

## 5. Configuration & Inheritance Model

The configuration architecture decouples global user identity and default preferences from repository-specific requirements.

### 5.1 Storage Hierarchy
1. **Global Configuration Directory**:
   - Resolved via `platformdirs.user_config_dir("ai-dev-toolkit")`:
     - Linux: `~/.config/ai-dev-toolkit/config.yaml`
     - macOS: `~/Library/Application Support/ai-dev-toolkit/config.yaml`
     - Windows: `%APPDATA%\ai-dev-toolkit\config.yaml`
2. **Global Shared Library Directory**:
   - Resolved via `platformdirs.user_data_dir("ai-dev-toolkit")`:
     - Stores cached canonical rules, custom profiles, and user-authored skills.
3. **Project Local Configuration**:
   - Located at `<project_root>/.ai/config.yaml`.
   - Accompanied by `<project_root>/.ai/sync-manifest.json`.

### 5.2 Inheritance and Precedence Rules
- Project configuration inherits all global rules and active agents unless explicitly disabled via an exclusion list (e.g., `excluded_rules: ["testing/strict-tdd"]`).
- Project configuration can declare project-specific rules in `.ai/rules/*.md` which take precedence over global rules during adapter rendering.
- When conflicts occur between profiles (e.g., conflicting formatting rules between two languages), explicit project-level overrides in `.ai/config.yaml` take precedence.

---

## 6. Canonical Resource Model & Storage Architecture

### 6.1 The Four Canonical Resource Classes
The toolkit recognizes four distinct classes of development knowledge:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        Canonical Resource Model                        │
├─────────────────┬─────────────────┬──────────────────┬─────────────────┤
│    1. Rules     │  2. Templates   │    3. Skills     │   4. Profiles   │
│  (Declarative   │   (Document     │   (Procedural    │  (Composable    │
│   Directives)   │   Scaffolding)  │    Workflows)    │   Ecosystems)   │
├─────────────────┼─────────────────┼──────────────────┼─────────────────┤
│ markdown (.md)  │  Jinja2 (.j2)   │ skill.yaml + md  │ profile.yaml    │
│ Atomic, tagged  │ Parameterized   │ Multi-step agent │ Bundles rules,  │
│ domain rules    │ repo blueprints │ capabilities     │ skills & tools  │
└─────────────────┴─────────────────┴──────────────────┴─────────────────┘
```

### 6.2 Generation vs. Linking vs. Copying
- **Agent Instructions** (`CLAUDE.md`, `.github/copilot-instructions.md`): Generated dynamically by adapters by synthesizing canonical rules, tech profiles, and project metadata.
- **Documentation Templates** (`README.md`, `SPEC.md`, `PLAN.md`): Rendered into project root upon initialization as standalone, user-owned files.
- **Agent Skills**: Copied into the target agent's supported workspace path (or symlinked on systems supporting non-privileged symlinks, with safe fallback to full copies on Windows).

---

## 7. Conceptual Data & Metadata Model

The system uses typed Pydantic models for all entities:

```mermaid
classDiagram
    class ToolkitConfig {
        +str version
        +UserPreferences preferences
        +List~str~ default_agents
        +List~str~ default_profiles
    }

    class Rule {
        +str id
        +str domain
        +str title
        +str content
        +List~str~ tags
        +str version
    }

    class Template {
        +str name
        +str destination_path
        +str template_content
        +List~str~ required_variables
    }

    class TechnologyProfile {
        +str name
        +List~str~ extends
        +List~str~ included_rules
        +List~str~ required_tools
        +List~str~ templates
    }

    class AgentAdapter {
        +str agent_id
        +str display_name
        +List~str~ target_files
        +generate_config(context)
    }

    class SyncManifest {
        +str toolkit_version
        +datetime last_synced
        +List~TrackedFile~ files
    }

    class TrackedFile {
        +str file_path
        +str origin_template
        +str base_checksum
        +str ownership
    }

    ToolkitConfig --> TechnologyProfile
    TechnologyProfile --> Rule
    TechnologyProfile --> Template
    SyncManifest --> TrackedFile
```

### 7.1 Entity Definitions
- **`Rule`**: Atomic guideline (e.g., `git/conventional-commits`). Validated for unique ID and non-empty content.
- **`Template`**: Jinja2 source with defined destination and schema variables.
- **`TechnologyProfile`**: Composition definition listing required tools, rules, and default templates.
- **`ToolDetectionResult`**: Status enum, executable path, detected version string, authentication boolean, and error log.
- **`SyncManifest`**: JSON metadata file stored at `.ai/sync-manifest.json` tracking SHA-256 hashes of all generated files to guarantee safe updates.

---

## 8. End-to-End System Workflows

### 8.1 Workflow A: Environment Diagnostics (`ai doctor`)
1. User invokes `ai doctor` (optionally `--tool <name>` or `--json`).
2. CLI delegates to `DoctorRunner`.
3. `DoctorRunner` queries `DetectEngine` for all registered tool definitions.
4. For each tool:
   - Check executable on `PATH` via `shutil.which`.
   - Run safe version probe command (`--version`) with a 5-second timeout.
   - Run authentication probe (e.g., `gh auth status`, `docker info`) if version probe succeeds.
   - Map results into `ToolDetectionResult`.
5. Aggregate findings into an overall environment health score.
6. Render rich summary table and actionable recommendations (e.g., "Install `uv` via `curl -LsSf https://astral.sh/uv/install.sh`").

### 8.2 Workflow B: Project Initialization (`ai init`)

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant CLI as Typer CLI
    participant Core as Init Orchestrator
    participant Detect as Detect Engine
    participant Profile as Profile Engine
    participant Template as Template Engine
    participant Adapter as Agent Adapter
    participant Disk as Target Filesystem

    Dev->>CLI: ai init [path]
    CLI->>Core: initialize_project(target_dir, options)
    Core->>Disk: Inspect directory & existing files
    Core->>Detect: Detect project traits (e.g., pyproject.toml, package.json)
    Detect-->>Core: Detected technologies (Python, Docker)
    Core->>Profile: Resolve matching profiles & rules
    Core->>Dev: Prompt confirmation for selected profiles & agents
    Dev-->>Core: Confirmed (Python, Docker, GitHub Copilot, Claude Code)
    Core->>Template: Render templates (README.md, AGENTS.md, SPEC.md)
    Template->>Disk: Write files (verify no clobbering)
    Core->>Adapter: Generate agent instructions
    Adapter->>Disk: Write CLAUDE.md, .github/copilot-instructions.md
    Core->>Disk: Write .ai/config.yaml & .ai/sync-manifest.json
    Core-->>CLI: InitializationReport
    CLI-->>Dev: Display success checklist & next steps
```

### 8.3 Workflow C: Project Synchronization (`ai sync`)

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer
    participant CLI as Typer CLI
    participant Sync as Sync Manager
    participant Manifest as .ai/sync-manifest.json
    participant Disk as Project Files

    Dev->>CLI: ai sync
    CLI->>Sync: synchronize(target_dir, dry_run=False)
    Sync->>Manifest: Load last-synced checksums
    Sync->>Disk: Calculate current local file checksums
    Sync->>Sync: Compare (Base vs Local vs Upstream)
    alt Local unmodified
        Sync->>Disk: Apply upstream template updates
    else Local modified & upstream changed (Conflict)
        Sync->>Dev: Warn Conflict: file modified by user
        Sync->>Dev: Prompt: [K]eep / [O]verwrite / [S]ide-by-side
        Dev-->>Sync: User choice
        Sync->>Disk: Execute safe resolution
    end
    Sync->>Manifest: Update manifest with new hashes
    Sync-->>CLI: SyncReport
    CLI-->>Dev: Print summary
```

---

## 9. Security and Safety Architecture

1. **Principle of Least Privilege**:
   - File manipulation is restricted strictly to the user's home configuration directory and the explicit target project directory.
   - Operations outside the target directory root (e.g., path traversal like `../../etc`) are actively blocked and raise validation errors.
2. **Secret Hygiene**:
   - The toolkit configuration schema strictly forbids storing passwords, bearer tokens, or API keys.
   - Environment diagnostic commands sanitize output and redact strings matching regex patterns for secrets (JWTs, AWS keys, GitHub tokens, private keys).
3. **Execution Safety**:
   - Tool detection commands are hardcoded, hermetic, and read-only (e.g., `--version`, `status`). Arbitrary user-defined shell hooks are never executed automatically.
   - Templates are rendered using Jinja2 with strict sandboxing; execution of Python built-ins or arbitrary system calls during template rendering is blocked.
4. **Non-Destructive File Guarantees**:
   - Existing files are never overwritten without explicit interactive confirmation or an explicit override flag (`--force`).
   - If an overwrite is confirmed, the system creates a timestamped backup copy (`.bak`) in `.ai/backups/`.

---

## 10. Cross-Platform Architecture & OS Abstractions

### 10.1 Uniform Filesystem Abstraction
- All internal path calculations MUST use `pathlib.Path`.
- String-based path concatenation (e.g., `dir + "/" + file`) is strictly prohibited.
- Path normalization (`Path.resolve()`) is enforced before path comparisons to prevent casing discrepancies on Windows/macOS.

### 10.2 System Application Directories
Using `platformdirs`, standard paths are resolved consistently:
- **Global Config**:
  - Windows: `%APPDATA%\ai-dev-toolkit`
  - Linux: `${XDG_CONFIG_HOME:-~/.config}/ai-dev-toolkit`
  - macOS: `~/Library/Application Support/ai-dev-toolkit`
- **Global Data/Templates**:
  - Windows: `%LOCALAPPDATA%\ai-dev-toolkit`
  - Linux: `${XDG_DATA_HOME:-~/.local/share}/ai-dev-toolkit`
  - macOS: `~/Library/Application Support/ai-dev-toolkit`

### 10.3 Process Execution & Shell Isolation
- All external tool queries run via `subprocess.run` with `shell=False`, passing arguments as structured lists to eliminate shell injection vulnerabilities.
- Executables are resolved cross-platform using `shutil.which`, accounting for Windows `.exe`, `.cmd`, and `.bat` extensions transparently.
- Process timeouts are strictly enforced (maximum 5 seconds per probe) to prevent CLI hanging on deadlocks or interactive prompts.

### 10.4 Windows Symlink Fallback
- On Windows, creating symbolic links requires elevated Developer Mode or Administrator privileges.
- When symlink creation raises an `OSError` or permission failure, the system automatically falls back to full file copying with a record in the synchronization manifest.

---

## 11. System Quality Attributes & Measurable Criteria

| Quality Attribute | Goal / Requirement | Measurable Acceptance Metric |
|:---|:---|:---|
| **Portability** | Identical behavior across OSs | Automated CI runs on Ubuntu, macOS, and Windows with 100% test parity. |
| **Performance** | Instantaneous CLI response | `ai --help` and `ai --version` execute in `< 150ms`. `ai doctor` completes in `< 3.0s`. |
| **Reliability** | Zero unintended data loss | 100% of conflicting file overwrites trigger a prompt or `.bak` creation; zero silent clobbers in test suite. |
| **Extensibility** | Rapid adapter integration | Adding a new agent adapter requires implementing 1 typed interface class and `< 150` lines of code. |
| **Maintainability** | High test coverage | Minimum 85% branch coverage across all core modules (`core`, `config`, `detect`, `adapters`). |
| **Security** | Zero token leakage | 100% of environment diagnostic logs pass automated regex-based secret scanner tests. |

---

## 12. MVP Boundaries vs. Future Extensions

### 12.1 Included in MVP (Phase 1 Baseline)
- Core CLI commands: `ai init`, `ai doctor`, `ai update`, `ai sync`, `ai list`, `ai --version`.
- Environment detection for 10 core tools: Git, GitHub CLI, Docker, Docker Compose, Python, Node.js, npm, uv, AWS CLI, Terraform.
- Initial agent adapters: OpenAI Codex, GitHub Copilot, Claude Code.
- Canonical templates: `AGENTS.md`, `SPEC.md`, `PLAN.md`, `ARCHITECTURE.md`, `TASK.md`, `README.md`.
- 5 Composable tech profiles: Python, Node.js, Docker, Cloud, Machine Learning.
- Cross-platform support for Linux, macOS, and Windows.
- Local configuration and manifest-based synchronization engine.

### 12.2 Future Extensions (Explicitly Deferred)
- Remote team registry and centralized Git-based rule repositories.
- Web or desktop graphical user interface (GUI).
- Dynamic third-party plugin marketplace.
- Additional agent adapters (e.g., Windsurf, Cursor, Aider, Devin).
- Bi-directional telemetry and cloud synchronizations.

---

## 13. Specification Decomposition Strategy & Roadmap

To ensure modular, testable, and parallel development, the system is decomposed into 7 focused feature specifications:

```mermaid
flowchart TD
    SPEC01["SPEC-001: Master System Architecture\n(This Specification)"]
    SPEC02["SPEC-002: Project Foundation & CLI Framework\n(uv, Typer, Pydantic, Config Base)"]
    SPEC03["SPEC-003: Environment Discovery & Doctor Subsystem\n(Tool Detectors, Health Checkers)"]
    SPEC04["SPEC-004: Canonical Rules, Profiles & Template Engine\n(Jinja2, Composable Profiles)"]
    SPEC05["SPEC-005: Agent Adapters Engine\n(Codex, Copilot, Claude Code Adapters)"]
    SPEC06["SPEC-006: Project Initialization Workflow\n(ai init Lifecycle & Scaffolding)"]
    SPEC07["SPEC-007: Synchronization & Lifecycle Engine\n(ai sync, 3-way Merging, Checksums)"]

    SPEC01 --> SPEC02
    SPEC02 --> SPEC03
    SPEC02 --> SPEC04
    SPEC04 --> SPEC05
    SPEC03 --> SPEC06
    SPEC04 --> SPEC06
    SPEC05 --> SPEC06
    SPEC06 --> SPEC07
```

### 13.1 Feature Specifications Breakdown

#### SPEC-001: Master System Architecture Specification
- **Scope**: Overall architecture, boundaries, data model, workflows, and quality standards (this document).
- **Status**: Complete / Ratified.

#### SPEC-002: Project Foundation, Packaging & CLI Core
- **Objective**: Establish the Python package structure using `uv`, core Pydantic configuration schemas, and the base Typer CLI.
- **Deliverables**: `pyproject.toml`, `src/ai_dev_toolkit/cli/`, base config loader, version flag.
- **Priority**: P0 (Blocks all further development).

#### SPEC-003: Environment Discovery & Doctor Subsystem (`ai doctor`)
- **Objective**: Implement cross-platform tool discovery, safe execution probes, and formatted health reporting.
- **Deliverables**: `src/ai_dev_toolkit/detect/`, tool definitions, `ai doctor` command.
- **Priority**: P1 (Independent, high developer value).

#### SPEC-004: Canonical Rules, Profiles & Template Rendering Engine
- **Objective**: Implement canonical rule categories, Jinja2 template rendering, and composable tech profiles.
- **Deliverables**: `src/ai_dev_toolkit/templates/`, `src/ai_dev_toolkit/profiles/`, `src/ai_dev_toolkit/rules/`.
- **Priority**: P1 (Prerequisite for adapters and initialization).

#### SPEC-005: AI Agent Integration Adapters
- **Objective**: Implement dedicated translation adapters for OpenAI Codex, GitHub Copilot, and Claude Code.
- **Deliverables**: `src/ai_dev_toolkit/adapters/` (CodexAdapter, CopilotAdapter, ClaudeAdapter).
- **Priority**: P1 (Requires SPEC-004).

#### SPEC-006: Project Initialization Workflow (`ai init`)
- **Objective**: Implement the full 11-step project initialization engine, interactive prompts, and manifest generation.
- **Deliverables**: `src/ai_dev_toolkit/init/`, `ai init` command, summary reporter.
- **Priority**: P1 (Requires SPEC-002, SPEC-003, SPEC-004, SPEC-005).

#### SPEC-007: Synchronization, Drift Detection & Safe Updates (`ai sync`, `ai update`)
- **Objective**: Implement 3-way checksum comparison, non-destructive file updates, and conflict resolution.
- **Deliverables**: `src/ai_dev_toolkit/sync/`, `ai sync` command, backup generator.
- **Priority**: P2 (Requires SPEC-006).

---

## 14. Open Architectural Decisions & Human Approval Items

The following architectural decisions are documented for user and team approval before starting implementation of `SPEC-002`:

1. **Minimum Python Runtime**:
   - *Confirmed Decision*: **Python >= 3.11**.
   - *Rationale*: Python 3.11 offers 10-60% runtime speedup, native `tomllib`, modern typing constructs, and improved exception formatting.
2. **Initial Agent Baseline**:
   - *Confirmed Decision*: **OpenAI Codex**, **GitHub Copilot**, and **Claude Code** form the initial Phase 1 adapter trio.
   - *Recommendation*: Add an Antigravity adapter as an early extension in Phase 2.
3. **Packaging Tool**:
   - *Confirmed Decision*: **uv** is the official package and environment manager.

---

**Ratified by Principal Architect & Systems Engineering Team**  
*AI Dev Toolkit — Standardizing AI-Assisted Engineering Everywhere.*

