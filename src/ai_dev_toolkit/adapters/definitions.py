"""Standard AI coding agent adapter definitions."""

from pathlib import Path

from ai_dev_toolkit.adapters.models import AgentDefinition

STANDARD_AGENTS: list[AgentDefinition] = [
    AgentDefinition(
        id="copilot",
        display_name="GitHub Copilot",
        config_file_path=Path(".github/copilot-instructions.md"),
        description="Native repository instructions for GitHub Copilot",
    ),
    AgentDefinition(
        id="claude",
        display_name="Claude Code",
        config_file_path=Path("CLAUDE.md"),
        description="Project memory and operational instructions for Claude Code",
    ),
    AgentDefinition(
        id="codex",
        display_name="OpenAI Codex",
        config_file_path=Path(".codex/instructions.md"),
        description="Configuration and instructions for OpenAI Codex",
    ),
]

