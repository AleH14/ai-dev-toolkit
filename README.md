# AI Dev Toolkit

A cross-platform personal development infrastructure designed to standardize and streamline how AI coding agents work across software projects.

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Checked with mypy](https://img.shields.io/badge/mypy-checked-blue.svg)](http://mypy-lang.org/)

---

## Overview

**AI Dev Toolkit** eliminates repetitive agent configuration by providing a unified, agent-agnostic core that translates canonical engineering standards into native configurations for **GitHub Copilot**, **Claude Code**, **OpenAI Codex**, **Google Antigravity**, and **Devin**.

- **Agent-Agnostic Canonical Core**: Define engineering standards once; generate native agent configurations automatically.
- **Specification-Driven Development (SDD)**: Native workflow support (`spec`, `plan`, `tasks`, `implement`).
- **Composable Technology Profiles**: Stack profiles (`python`, `node`, `docker`, `cloud`, `ml`) that synthesize rules and documentation blueprints.
- **Environment Diagnostics (`ai doctor`)**: Inspect local toolchains, language runtimes, package managers, and agent readiness.
- **Project Bootstrapping (`ai init`)**: 11-step project initialization engine with stack trait detection and state tracking.
- **3-Way Synchronization (`ai sync`)**: Reconcile canonical updates with local projects with non-destructive conflict handling.

---

## Installation

### With `uv` (Recommended)
```bash
# Clone the repository
git clone https://github.com/AleH14/ai-dev-toolkit.git
cd ai-dev-toolkit

# Install dependencies into virtual environment
uv sync

# Run via uv
uv run ai --help
```

### Install as a Global CLI Tool
```bash
uv tool install .
# Or via pip
pip install .
```

---

## CLI Usage Guide

### 1. Inspect Environment & Health (`ai doctor`)

Verify host toolchains, language runtimes, and AI coding agent readiness:

```bash
# Run full diagnostic suite
ai doctor

# Diagnose a specific tool
ai doctor uv
ai doctor docker

# Strict mode for CI pipelines (exits code 3 if any tool is missing)
ai doctor --strict

# Machine-readable JSON output
ai doctor --json
```

---

### 2. List Available Resources (`ai list`)

Explore catalog of canonical rules, technology profiles, agent adapters, and skills:

```bash
# List all resources
ai list

# Filter by resource type
ai list profiles
ai list rules
ai list agents
ai list skills

# Machine-readable output
ai list --json
```

---

### 3. Bootstrap a Project (`ai init`)

Initialize a repository with canonical blueprints (`README.md`, `AGENTS.md`), agent instructions, `.ai/config.yaml`, and `.ai/sync-manifest.json`:

```bash
# Auto-detect technology traits (Python, Node, Docker) and initialize
ai init

# Specify custom profiles and target coding agents
ai init --profile python --profile docker --agent copilot --agent claude

# Target all supported coding agents (Copilot, Claude, Codex, Antigravity, Devin)
ai init --all-agents

# Preview planned file operations without writing to disk
ai init --dry-run

# Output machine-readable JSON InitializationReport
ai init --dry-run --json

# Overwrite existing files (creates timestamped .bak backups)
ai init --force
```

---

### 4. Synchronize & Reconcile Updates (`ai sync`)

Reconcile local repository files with canonical standards using deterministic 3-way drift analysis (`Base` manifest vs `Local` disk vs `Upstream` templates):

```bash
# Synchronize local repository with upstream canonical updates
ai sync

# Preview synchronization actions without disk mutation
ai sync --dry-run

# Machine-readable JSON report
ai sync --json

# CI / Audit mode (exits code 0 if 100% in sync, exits code 1 if drift detected)
ai sync --check

# Non-destructive conflict handling:
# 1. Default (incoming): writes upstream version to <path>.incoming, preserving user edits
ai sync --strategy incoming

# 2. Overwrite with backup: saves user edits to <path>.bak and applies upstream
ai sync --force

# 3. Keep local: preserves user edits and updates manifest baseline
ai sync --strategy keep
```

---

## Supported AI Coding Agents

| Agent | Config File | Rule Partitioning | Native Capabilities |
|:---|:---|:---|:---|
| **GitHub Copilot** | `.github/copilot-instructions.md` | Single file instructions | Copilot Workspace & IDE chat |
| **Claude Code** | `CLAUDE.md` & `.claude/` | Partitioned `.claude/rules/*.md` | Enforced permissions (`settings.json`), skills, subagents |
| **OpenAI Codex** | `.codex/instructions.md` | Single file prompt instructions | Cloud sandbox, repo indexing |
| **Google Antigravity** | `AGENTS.md` & `.gemini/rules/*.md` | Partitioned modular rules | Multi-agent workflows, sidecars, skills |
| **Devin** | `.devin/instructions.md` | Autonomous runbook & playbooks | Headless agent execution, automated tasks |

### Claude Code Layout

`--agent claude` generates a slim `CLAUDE.md` index plus a native `.claude/` directory:

```text
CLAUDE.md                     # profiles, toolchain, boundaries, index
.claude/
  settings.json               # permissions: allow / ask / deny
  rules/<domain>.md           # one file per canonical rule domain (8)
  skills/<id>/SKILL.md        # sdd-workflow, doctor-environment, git-workflow
  agents/<name>.md            # code-reviewer, spec-writer
```

`settings.json` asks before `git commit`, `git push`, and `gh pr create`, and denies
force-push, `git reset --hard`, and reading `.env` / `secrets/`. Personal overrides belong in
`.claude/settings.local.json`, which the toolkit never generates; keep it out of version control.

---

## Architecture & Governance

AI Dev Toolkit is governed by the [**AI Dev Toolkit Constitution**](.specify/memory/constitution.md) and [**Master System Architecture**](docs/architecture/SYSTEM_SPEC.md):

- **Cross-Platform Parity**: Linux, macOS, and Windows treated as first-class citizens using Python standard library path abstractions.
- **Non-Destructive Defaults**: User modifications are never overwritten silently. Conflicts generate `.incoming` or `.bak` files.
- **Deterministic Validation**: All models and manifests are strictly validated using Pydantic v2 (`extra="forbid"`).
- **Controlled Version Control**: Automated tools never commit, push, or open pull requests without explicit authorization.

---

## Development & Testing

```bash
# Run unit and integration tests (113+ tests)
uv run pytest

# Run tests with coverage report (>= 90% required)
uv run pytest --cov=src

# Run static type checking
uv run mypy src tests

# Run code linting and formatting
uv run ruff check src tests
uv run ruff format src tests
```

---

## License

This project is licensed under the [MIT License](LICENSE).
