# Feature Specification: Project Foundation, Packaging & CLI Core

**Feature Branch**: `002-project-foundation`

**Created**: 2026-11-07

**Status**: Draft

**Input**: User description: "Project Foundation, Packaging and CLI Core (SPEC-002)"

**Governing Architecture**: [`docs/architecture/SYSTEM_SPEC.md`](../../docs/architecture/SYSTEM_SPEC.md)  
**Governing Constitution**: [`.specify/memory/constitution.md`](../../memory/constitution.md)

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Command-Line Interface Foundation & Discovery (Priority: P1)

As a software developer, I need an intuitive, fast, and responsive command-line interface (`ai`) so that I can discover available toolkit commands, verify the installed version, and run commands with predictable output formatting across all supported operating systems.

**Why this priority**: The CLI is the primary user-facing interface and entry point for all toolkit capabilities. Without a robust CLI dispatch foundation, no other subsystem (`doctor`, `init`, `sync`) can be accessed by users or AI agents.

**Independent Test**: Can be independently verified by executing `ai --help`, `ai --version`, and `ai --json --version`, ensuring exit code `0`, rapid sub-second execution, and valid formatted terminal output or JSON output.

**Acceptance Scenarios**:

1. **Given** the toolkit is installed on the host operating system, **When** the user executes `ai --version` or `ai -V`, **Then** the system outputs the current semantic version string and platform architecture with exit code `0`.
2. **Given** any command invocation, **When** the user appends `--json`, **Then** the CLI suppresses decorative terminal styling and prints a machine-readable JSON payload to standard output.
3. **Given** the user requests command guidance via `ai --help` or `ai [command] --help`, **When** the help screen renders, **Then** all available top-level commands (`doctor`, `init`, `sync`, `list`) and options are clearly displayed with descriptions and standard exit code expectations.
4. **Given** invalid or unknown flags (e.g., `ai --invalid-flag`), **When** invoked, **Then** the CLI displays a helpful error message and terminates with exit code `2` (Usage Error).

---

### User Story 2 - Cross-Platform Configuration Management (Priority: P2)

As a developer, I need the toolkit to automatically resolve and manage my global and project-level configuration in standard operating system directories so that my preferences persist without requiring manual path configuration or environment variable management.

**Why this priority**: Centralized, schema-validated configuration ensures predictable tool behavior and provides the foundation for user preferences, default agents, and active tech profiles.

**Independent Test**: Can be independently tested by loading default configuration without existing config files, writing custom user preferences to the OS config directory, and verifying that the configuration loader properly parses, validates, and reports schema errors.

**Acceptance Scenarios**:

1. **Given** a fresh installation with no prior configuration files, **When** the configuration subsystem initializes, **Then** it cleanly supplies default settings (default profiles, default agents, and rich formatting) without crashing.
2. **Given** a host environment on Linux, macOS, or Windows, **When** resolving the user configuration path, **Then** the system resolves to the standard platform directory (e.g., XDG config home on Linux, Application Support on macOS, AppData on Windows).
3. **Given** a malformed YAML configuration file, **When** the toolkit attempts to read it, **Then** it rejects invalid keys, outputs an actionable validation error pointing to the offending field, and does not corrupt existing files.

---

### User Story 3 - Extensible Subsystem Command Stubs (Priority: P3)

As an engineer developing subsequent feature modules (such as `ai doctor` and `ai init`), I need clean, decoupled command stubs registered in the CLI hierarchy so that subsequent specifications can implement business logic independently without refactoring the root application structure.

**Why this priority**: Enforces Constitutional Principle 2 (Modular Architecture) from day one by providing explicit boundaries between the CLI presentation tier and core orchestration.

**Independent Test**: Can be independently tested by running `ai doctor --help`, `ai init --help`, `ai sync --help`, and `ai list --help`, confirming that each sub-command is registered, validates its arguments, and exposes its defined options.

**Acceptance Scenarios**:

1. **Given** registered command stubs (`doctor`, `init`, `sync`, `list`), **When** invoked, **Then** each command displays its planned options, arguments, and help descriptions conforming to the CLI contract.
2. **Given** non-implemented sub-command execution during foundation phase, **When** invoked directly, **Then** the CLI provides a clear status notice directing the user to the governing specification rather than producing an unhandled stack trace.

---

### Edge Cases

- **Platform Path Differences**: How does the configuration loader handle backslashes vs. forward slashes across Windows and POSIX systems? Path resolution relies strictly on standard path abstractions, ensuring uniform behavior regardless of OS conventions.
- **Missing or Read-Only Configuration Directories**: How does the system respond if the user's home configuration directory is read-only or temporarily inaccessible? The system falls back to in-memory safe defaults and emits a non-fatal warning on `stderr`.
- **Interrupted CLI Invocations**: How does the CLI handle SIGINT (Ctrl+C)? The CLI intercepts keyboard interrupts and terminates cleanly with standardized exit code `130`.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a standard Python package structure using the `src/` layout managed via `uv`.
- **FR-002**: The package configuration (`pyproject.toml`) MUST declare project metadata, enforce Python runtime `>= 3.11`, define runtime dependencies (`typer`, `pydantic>=2.0`, `pyyaml`, `jinja2`, `platformdirs`, `rich`), and declare the CLI executable console script `ai`.
- **FR-003**: The CLI MUST implement global options: `--version` / `-V`, `--help` / `-h`, `--json`, `--quiet` / `-q`, and `--verbose` / `-v`.
- **FR-004**: The CLI MUST enforce standardized exit codes: `0` (Success), `1` (General Error), `2` (Usage Error), and `130` (Interrupted).
- **FR-005**: The configuration module MUST implement Pydantic v2 data models for `ToolkitConfig` and `UserPreferences` with strict validation rules.
- **FR-006**: The configuration module MUST locate and load configuration files from standard OS locations using `platformdirs` across Windows, macOS, and Linux.
- **FR-007**: The CLI MUST register top-level command groups (`doctor`, `init`, `sync`, `list`) with structured argument validation and documented help strings matching the CLI Interface Contract.
- **FR-008**: The package MUST include automated tests with `pytest` verifying CLI entrypoints, exit codes, JSON output formatting, and configuration schema parsing.

### Key Entities

- **`ToolkitConfig`**: The primary configuration model containing toolkit version, user preferences, default agents, and active profiles.
- **`UserPreferences`**: User-specific behavior preferences including output format (rich vs. JSON), backup toggles, and logging verbosity.
- **`CLIContext`**: In-memory execution context passed through Typer containing global flags (JSON mode, verbosity, config paths).

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: The CLI binary (`ai`) executes `ai --version` and `ai --help` in under 150 milliseconds on all supported operating systems.
- **SC-002**: 100% of CLI commands support the `--json` flag and output strictly valid JSON conforming to the interface contract.
- **SC-003**: 100% of unit tests pass under `pytest` with zero warnings or environment leakages.
- **SC-004**: Configuration validation rejects 100% of malformed YAML inputs with descriptive, line-referenced error messages.
- **SC-005**: The package installs cleanly and deterministically in a fresh virtual environment using `uv sync` without external system dependencies beyond Python 3.11+.

---

## Assumptions

- Python 3.11 or greater is installed on the host machine.
- `uv` is available on the development and target environments for virtual environment and package dependency management.
- The root CLI command binary is named `ai` as defined in the master architecture specification.
- Sub-command business logic for `doctor`, `init`, and `sync` will be implemented in subsequent feature specifications (`SPEC-003`, `SPEC-006`, `SPEC-007`).
