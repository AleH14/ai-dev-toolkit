# Feature Specification: AI Agent Integration Adapters

**Feature Branch**: `005-agent-adapters`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "AI Agent Integration Adapters (SPEC-005) including GitHub Copilot, Claude Code, OpenAI Codex, Antigravity, and Devin"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Sections 4.8, 7)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md) (Principles 1, 2, 3, 5, 8, 10)  
**Preceding Features**: [`SPEC-002`](../002-project-foundation), [`SPEC-003`](../003-environment-doctor), [`SPEC-004`](../004-rules-templates-profiles)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Core Coding Assistant Adapters (Copilot, Claude Code, Codex) (Priority: P1) 🎯 MVP

As a developer configuring an AI-assisted engineering workspace, I need the toolkit to transform canonical rules and composable technology profiles into native instruction files for widely used coding assistants (GitHub Copilot, Claude Code, OpenAI Codex) so that all developers on my team receive consistent AI assistance without manually formatting agent instruction files.

**Why this priority**: GitHub Copilot, Claude Code, and OpenAI Codex represent the foundational coding agents used daily by engineering teams. Establishing their translation adapters provides immediate MVP utility and validates the adapter translation interface.

**Independent Test**: Programmatically execute adapters for Copilot, Claude Code, and Codex against a set of canonical rules and profiles; verify that `.github/copilot-instructions.md`, `CLAUDE.md`, and `.codex/instructions.md` are accurately generated with correct native headers, domain sections, and zero raw template artifacts.

**Acceptance Scenarios**:

1. **Given** a composite project profile with active rules, **When** invoking the GitHub Copilot adapter, **Then** it generates `.github/copilot-instructions.md` formatted with Copilot-optimized markdown sections and path constraints.
2. **Given** active canonical rules, **When** invoking the Claude Code adapter, **Then** it generates `CLAUDE.md` incorporating concise project commands, guidelines, and memory sections formatted for Claude's prompt structure.
3. **Given** active canonical rules, **When** invoking the OpenAI Codex adapter, **Then** it generates `.codex/instructions.md` containing declarative developer guidance and project context.
4. **Given** an adapter generation request, **When** dry-run mode is enabled, **Then** target file contents and paths are returned in-memory without modifying the filesystem.

---

### User Story 2 - Autonomous Coding Agent Adapters (Antigravity & Devin) (Priority: P2)

As an engineer working with autonomous coding agents (Google Antigravity, Cognition Devin), I need dedicated adapters that translate canonical rules, project runtimes, and procedural skills into autonomous agent configurations (e.g. Antigravity rules/skills tree and Devin playbook instructions) so that autonomous agents execute complex multi-step workflows while strictly adhering to repository standards.

**Why this priority**: Autonomous agents perform multi-step modifications and execute terminal actions autonomously; they require structured rule enforcement (such as "never commit without approval" and "preserve comments") and skill integration beyond standard inline completion tools.

**Independent Test**: Generate configurations using the Antigravity and Devin adapters; verify that Antigravity rules are partitioned into appropriate domain rule files and Devin instructions contain environment setup and workflow constraints.

**Acceptance Scenarios**:

1. **Given** active canonical engineering rules, **When** invoking the Antigravity adapter, **Then** it generates `.agent/rules/` with domain-specific rule files alongside a unified `AGENTS.md` operational guideline.
2. **Given** active canonical engineering rules and tool definitions, **When** invoking the Devin adapter, **Then** it generates `.devin/instructions.md` containing environment bootstrapping steps, verified tool commands, and architectural boundaries.
3. **Given** autonomous agent adapters, **When** rendering safety and behavior directives, **Then** critical constraints (such as non-destructive operations and explicit commit authorization) are given prominent placement.

---

### User Story 3 - Adapter Registry, Validation & Collision Detection (Priority: P3)

As a developer or automation workflow (`ai init` / `ai sync`), I need a centralized Agent Adapter Registry to query available adapters, inspect their target file paths, validate requested agent IDs, and detect potential file collisions before disk writes occur.

**Why this priority**: Ensures clean decoupling between agent adapters and upstream CLI initialization/synchronization commands (`SPEC-006` and `SPEC-007`), preventing file collisions when generating multiple agent configurations simultaneously.

**Independent Test**: Query the registry for all registered agent adapters; verify metadata retrieval, validation of unknown agent identifiers, and detection of target path overlaps.

**Acceptance Scenarios**:

1. **Given** the adapter registry, **When** querying supported agents, **Then** all 5 agents (Copilot, Claude, Codex, Antigravity, Devin) are returned with their unique IDs, display names, target paths, and capability descriptions.
2. **Given** an unsupported agent name, **When** requested, **Then** the registry raises a clear validation error indicating available options.
3. **Given** multiple selected agent adapters, **When** validating target file paths, **Then** the registry confirms each adapter writes to distinct paths with zero overwriting conflicts.

---

### Edge Cases

- **Empty Rules / Minimal Context**: How do adapters respond if a project has no custom rules or minimal profile definitions? Adapters must still generate valid, well-structured native files with core baseline instructions rather than blank files or broken formatting.
- **Pre-Existing Target Files**: How does the adapter layer handle existing agent files in the workspace? Adapters generate in-memory representations (`AgentOutputArtifact`) with content and checksums; file writing, non-destructive diffing, and user confirmation are delegated to the init/sync engines to preserve safety.
- **Conflicting Rule Directives**: How are contradictory rules handled by adapters? The adapters receive pre-validated, deduplicated rules from the rules and profiles engine (`SPEC-004`) ensuring consistent input.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST implement an agent adapter architecture in `src/ai_dev_toolkit/adapters/` providing a common `BaseAgentAdapter` interface.
- **FR-002**: The system MUST implement a GitHub Copilot adapter (`CopilotAdapter`) generating `.github/copilot-instructions.md`.
- **FR-003**: The system MUST implement a Claude Code adapter (`ClaudeAdapter`) generating `CLAUDE.md`.
- **FR-004**: The system MUST implement an OpenAI Codex adapter (`CodexAdapter`) generating `.codex/instructions.md`.
- **FR-005**: The system MUST implement an Antigravity adapter (`AntigravityAdapter`) generating `.agent/rules/` domain rule files and operational guidance.
- **FR-006**: The system MUST implement a Devin adapter (`DevinAdapter`) generating `.devin/instructions.md`.
- **FR-007**: Each adapter MUST accept project context, active technology profiles, resolved canonical rules, and required tools, returning an array of `AgentOutputArtifact` objects.
- **FR-008**: The system MUST provide an `AdapterRegistry` to discover, register, and instantiate adapters by unique agent ID (`copilot`, `claude`, `codex`, `antigravity`, `devin`).
- **FR-009**: The CLI `ai list agents` command MUST accurately display all 5 supported agent adapters, their target config paths, and descriptions.
- **FR-010**: All generated files MUST be deterministically reproducible from identical input contexts.

### Key Entities

- **`BaseAgentAdapter`**: Abstract base class declaring adapter identity, target file paths, and the `generate(context) -> list[AgentOutputArtifact]` method.
- **`AgentOutputArtifact`**: Immutable model representing a generated target file with `target_path`, `content`, `description`, and content hash.
- **`AdapterRegistry`**: Central registry providing adapter lookup, instantiation, listing, and target path conflict validation.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Instruction generation for any individual agent adapter executes in under 15 milliseconds.
- **SC-002**: Simultaneous generation for all 5 supported agents executes in under 50 milliseconds.
- **SC-003**: 100% of generated agent files render cleanly with zero raw template tags (`{{ ... }}` or `{% ... %}`) and valid native markdown structure.
- **SC-004**: Target configuration files generated by different adapters have 0 path overlap or collision.
- **SC-005**: 100% test coverage across all adapter implementations and registry operations.

---

## Assumptions

- Each agent adapter writes to its conventional, ecosystem-standard relative path.
- Antigravity adapter outputs domain rules under `.agent/rules/` adhering to Antigravity's rules and custom instructions format.
- Devin adapter outputs workspace setup and operational guidelines under `.devin/instructions.md`.
- Physical file writing to the disk, backup creation, and user confirmation will be executed by `SPEC-006` (`ai init`) and `SPEC-007` (`ai sync`).

