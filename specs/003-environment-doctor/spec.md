# Feature Specification: Environment Discovery & Doctor Subsystem

**Feature Branch**: `003-environment-doctor`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "Environment Discovery and Doctor Subsystem (SPEC-003)"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md) (Section 4.7)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md) (Principles 1, 6, 7, 8)  
**Preceding Feature**: [`specs/002-project-foundation/`](../002-project-foundation)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Full Environment Diagnostics & Health Assessment (Priority: P1) 🎯 MVP

As a software developer preparing to initialize or work on a project with AI coding agents, I need to run `ai doctor` so that I can immediately view a comprehensive, formatted assessment of all required development tools, runtimes, and local services without exposing sensitive credentials.

**Why this priority**: AI coding agents frequently fail or hallucinate when required system binaries (compilers, package managers, container engines) are absent or misconfigured. Diagnosing environment readiness is the prerequisite for reliable agent-assisted workflows.

**Independent Test**: Execute `ai doctor` in a terminal; verify that it inspects the 10 target developer tools, displays a formatted status table with clear status badges, prints an overall health score, and exits with code `0`.

**Acceptance Scenarios**:

1. **Given** a host environment on Linux, macOS, or Windows, **When** the user executes `ai doctor`, **Then** the system probes all 10 registered developer tools (Git, GitHub CLI, Docker, Docker Compose, Python, Node.js, npm, uv, AWS CLI, Terraform) using cross-platform executable resolution without blocking indefinitely.
2. **Given** tools present on the system, **When** probed, **Then** each tool is evaluated and classified into one of the 6 standardized status levels (`NOT_INSTALLED`, `INSTALLED`, `ACCESSIBLE`, `AUTHENTICATED`, `OPERATIONAL`, `INCONCLUSIVE`).
3. **Given** diagnostic outputs containing sensitive authorization tokens, **When** processed by the doctor engine, **Then** all secrets (GitHub tokens, AWS keys, bearer tokens) are sanitized in memory before terminal display or logging.

---

### User Story 2 - Targeted Single-Tool Inspection & Machine-Readable Output (Priority: P2)

As an engineer or automated agent, I need to inspect a specific tool (e.g., `ai doctor uv` or `ai doctor docker --json`) so that I can programmatically determine tool availability and version constraints before attempting build or initialization tasks.

**Why this priority**: Automated scripts and downstream workflows (`ai init`) need to query specific tool dependencies programmatically without parsing human terminal text.

**Independent Test**: Execute `ai doctor uv --json`, verify that the output is valid JSON matching the schema from the interface contract, contains executable path and version metadata, and exits with code `0`.

**Acceptance Scenarios**:

1. **Given** a specific tool argument (e.g. `ai doctor python`), **When** executed, **Then** only that specific tool is probed and detailed diagnostic metadata is displayed.
2. **Given** the `--json` option, **When** invoked for all tools or a single tool, **Then** decorative terminal formatting is omitted and a structured JSON payload conforming to the `ToolDetectionResult` schema is emitted to standard output.
3. **Given** an unknown tool argument (e.g. `ai doctor non-existent-tool`), **When** executed, **Then** the CLI displays a helpful error message listing valid tool identifiers and terminates with exit code `2`.

---

### User Story 3 - Strict Gate Verification & Remediation Guidance (Priority: P3)

As a CI/CD pipeline or developer preparing a pristine environment, I need a strict check flag (`ai doctor --strict`) with clear remediation guidance so that I can fail automation pipelines if dependencies are missing and provide actionable installation links to users.

**Why this priority**: Enables automated pre-flight checks in deployment or bootstrapping pipelines and assists developers with actionable fixes when tools are missing.

**Independent Test**: Run `ai doctor --strict` in an environment with at least one missing or unauthenticated tool; verify that the system outputs actionable installation instructions and terminates with exit code `3` (Health Check Warning).

**Acceptance Scenarios**:

1. **Given** the `--strict` flag, **When** any probed tool has status `NOT_INSTALLED` or `INCONCLUSIVE`, **Then** the command terminates with exit code `3`.
2. **Given** any tool identified as `NOT_INSTALLED`, **When** the diagnostic summary prints, **Then** official installation links or suggested package manager commands (e.g., `uv`, `brew`, `apt`) are provided for remediation.

---

### Edge Cases

- **Slow or Hanging Tools**: How does the system handle commands that hang waiting for network connections or user input (e.g., `docker info` when the daemon is hung, or `aws` waiting on SSO)? Every probe subprocess enforces a strict 5.0-second timeout, falling back gracefully to status `INCONCLUSIVE` without hanging the CLI.
- **Windows Executable Extensions**: How are binaries located on Windows where executables end in `.exe`, `.cmd`, or `.bat`? The system uses standard `shutil.which` searching the system `PATHEXT` environment variable.
- **Docker Compose Discrepancies**: How does the detector distinguish between modern `docker compose` (Docker CLI plugin) and legacy standalone `docker-compose`? The probe tests both modern and legacy invocation patterns, consolidating under a unified tool definition.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST implement a modular environment detection subsystem in `src/ai_dev_toolkit/detect/`.
- **FR-002**: The detector engine MUST define and support 10 initial developer tools:
  1. `git`: Version probe (`git --version`)
  2. `gh`: Version (`gh --version`) and authentication check (`gh auth status`)
  3. `docker`: Version (`docker --version`) and operational daemon check (`docker info`)
  4. `docker-compose`: Plugin or binary check (`docker compose version` / `docker-compose --version`)
  5. `python`: Runtime version (`python3 --version` / `python --version`)
  6. `node`: Node.js runtime version (`node --version`)
  7. `npm`: Node package manager version (`npm --version`)
  8. `uv`: Astral Python package manager (`uv --version`)
  9. `aws`: AWS command line interface version (`aws --version`) and optional auth check
  10. `terraform`: HashiCorp Terraform version (`terraform version`)
- **FR-003**: The detection engine MUST classify tool status into the 6-tier classification model: `NOT_INSTALLED`, `INSTALLED`, `ACCESSIBLE`, `AUTHENTICATED`, `OPERATIONAL`, `INCONCLUSIVE`.
- **FR-004**: Probing operations MUST be strictly non-invasive, read-only, and bounded by a 5.0-second timeout per probe.
- **FR-005**: All probe outputs MUST pass through an in-memory secret redaction filter masking API keys, GitHub tokens, AWS credentials, and Bearer tokens prior to display or storage.
- **FR-006**: The CLI MUST implement `ai doctor` with support for optional `[TOOL_NAME]` argument, `--strict` flag (exit code `3` on warning/missing), and `--json` flag.
- **FR-007**: Diagnostic reports MUST include actionable installation guides/URLs for any uninstalled tool.
- **FR-008**: The detection subsystem MUST include comprehensive automated tests with mock subprocess responses verifying status transitions, timeouts, and secret sanitization.

### Key Entities

- **`ToolStatus`**: Enumeration representing the 6 tool lifecycle states (`NOT_INSTALLED`, `INSTALLED`, `ACCESSIBLE`, `AUTHENTICATED`, `OPERATIONAL`, `INCONCLUSIVE`).
- **`ToolDefinition`**: Declarative model specifying tool identifier, display name, executable candidates, version probe arguments, regex patterns, auth commands, and installation URLs.
- **`ToolDetectionResult`**: Detailed diagnostic result record containing tool ID, status, resolved executable path, detected version, auth state, operational boolean, and error logs.
- **`EnvironmentReport`**: Aggregated diagnostic report containing host OS metadata, list of `ToolDetectionResult` items, and overall health assessment (`HEALTHY`, `WARNING`, `CRITICAL`).

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A full `ai doctor` diagnostic scan across all 10 tools executes in under 3.0 seconds in standard environments.
- **SC-002**: 100% of subprocess probe calls enforce a hard 5.0-second timeout; zero instances of indefinite CLI hanging on stalled daemons or network calls.
- **SC-003**: 100% of simulated secret tokens (GitHub personal access tokens, AWS access keys, JWTs) are completely redacted in diagnostic logs and terminal output.
- **SC-004**: When `--strict` is enabled, any missing or inconclusive tool reliably causes the command to exit with code `3`.
- **SC-005**: When `--json` is passed, the emitted output validates cleanly against the JSON schema defined in `specs/001-system-spec/contracts/cli-contract.md`.

---

## Assumptions

- The host operating system permits executing standard user-level commands (`shutil.which` and `subprocess.run`).
- Diagnostic probes are non-destructive and do not modify external configurations or provision cloud resources.
- `ai doctor` does not require root/administrator privileges to inspect tools.
