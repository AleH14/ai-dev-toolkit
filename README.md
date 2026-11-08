# AI Dev Toolkit

A cross-platform personal development infrastructure designed to standardize and streamline how AI coding agents work across software projects.

## Overview

AI Dev Toolkit eliminates repetitive agent configuration by providing a unified, agent-agnostic core for:

- **Global & Project-Specific Instructions**: Consistent engineering standards and rules.
- **Specification-Driven Development (SDD)**: Integrated templates and workflows (`spec`, `plan`, `tasks`).
- **Reusable Agent Skills & Profiles**: Technology-specific profiles (e.g., Python, TypeScript) and automation routines.
- **Environment Diagnostics**: Automated detection of local toolchains, runtimes, and developer environments.
- **Agent Configuration Adapters**: Translating canonical rules into native configurations for Antigravity, Cursor, Claude Code, GitHub Copilot, and more.

## Governance & Principles

This project is governed by the [AI Dev Toolkit Constitution](memory/constitution.md), ensuring:
- First-class cross-platform parity (Linux, macOS, Windows).
- Clean modular boundaries between CLI, Core, Detection, and Adapters.
- Non-destructive configuration and template synchronization.
- Rigorous automated testing and security hygiene.

## Tech Stack

- **Core**: Python >= 3.11
- **Package & Dependency Management**: [uv](https://docs.astral.sh/uv/)
- **CLI**: [Typer](https://typer.tiangolo.com/)
- **Validation**: [Pydantic v2](https://docs.pydantic.dev/)
- **Templates & Config**: PyYAML & Jinja2
- **Path Resolution**: platformdirs
- **Testing**: pytest

