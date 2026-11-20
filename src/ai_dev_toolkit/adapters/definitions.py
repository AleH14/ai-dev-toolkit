"""Standard AI coding agent adapter definitions."""

from pathlib import Path

from ai_dev_toolkit.adapters.models import AgentDefinition

STANDARD_AGENTS: list[AgentDefinition] = [
    AgentDefinition(
        id="copilot",
        display_name="GitHub Copilot",
        config_file_path=Path(".github/copilot-instructions.md"),
        description="Native repository instructions for GitHub Copilot",
        target_files=[Path(".github/copilot-instructions.md")],
        autonomous=False,
    ),
    AgentDefinition(
        id="claude",
        display_name="Claude Code",
        config_file_path=Path("CLAUDE.md"),
        description="Project memory and operational instructions for Claude Code",
        target_files=[
            Path("CLAUDE.md"),
            Path(".claude/settings.json"),
            Path(".claude/rules/core.md"),
            Path(".claude/rules/standards.md"),
            Path(".claude/rules/git.md"),
            Path(".claude/rules/security.md"),
            Path(".claude/rules/testing.md"),
            Path(".claude/rules/documentation.md"),
            Path(".claude/rules/communication.md"),
            Path(".claude/rules/agent_behavior.md"),
            Path(".claude/skills/sdd-workflow/SKILL.md"),
            Path(".claude/skills/doctor-environment/SKILL.md"),
            Path(".claude/skills/git-workflow/SKILL.md"),
            Path(".claude/agents/code-reviewer.md"),
            Path(".claude/agents/spec-writer.md"),
        ],
        autonomous=False,
    ),
    AgentDefinition(
        id="codex",
        display_name="OpenAI Codex",
        config_file_path=Path(".codex/instructions.md"),
        description="Configuration and instructions for OpenAI Codex",
        target_files=[Path(".codex/instructions.md")],
        autonomous=False,
    ),
    AgentDefinition(
        id="antigravity",
        display_name="Google Antigravity",
        config_file_path=Path("AGENTS.md"),
        description=("Operational guidelines and domain rules for Google Antigravity agents"),
        target_files=[
            Path("AGENTS.md"),
            Path(".agent/rules/core.md"),
            Path(".agent/rules/standards.md"),
            Path(".agent/rules/git.md"),
            Path(".agent/rules/security.md"),
            Path(".agent/rules/testing.md"),
            Path(".agent/rules/documentation.md"),
            Path(".agent/rules/communication.md"),
            Path(".agent/rules/agent_behavior.md"),
        ],
        autonomous=True,
    ),
    AgentDefinition(
        id="devin",
        display_name="Cognition Devin",
        config_file_path=Path(".devin/instructions.md"),
        description=("Autonomous developer playbook and workspace setup for Devin"),
        target_files=[Path(".devin/instructions.md")],
        autonomous=True,
    ),
]
