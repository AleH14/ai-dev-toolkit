"""Claude Code integration adapter."""

from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact


class ClaudeAdapter(BaseAgentAdapter):
    """Adapter generating CLAUDE.md for Claude Code."""

    id = "claude"
    display_name = "Claude Code"
    description = "Project memory and operational instructions for Claude Code"
    config_file_path = Path("CLAUDE.md")
    autonomous = False

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths."""
        return [self.config_file_path]

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate CLAUDE.md instructions file."""
        lines: list[str] = [
            f"# Project Instructions & Memory: {context.project_name}",
            "",
            "Operational guidelines and conventions for Claude Code.",
            "",
            "---",
            "",
            "## Active Technology Profiles",
            "",
        ]

        if context.profiles:
            for p in context.profiles:
                lines.append(f"- **{p}**")
        else:
            lines.append("- (No profiles specified)")

        lines.extend(
            [
                "",
                "## Required Toolchain",
                "",
            ]
        )
        if context.tools:
            for tool in context.tools:
                lines.append(f"- `{tool}`")
        else:
            lines.append("- (No external tools declared)")

        lines.extend(
            [
                "",
                "## Critical Behavioral Boundaries",
                "",
                "- Never run `git commit`, `git push`, or create PRs without explicit instruction.",
                "- Maintain documentation integrity: preserve unrelated comments and docstrings.",
                "- Never bypass permissions, authentication, network restrictions, or sandboxes.",
                "",
                "## Canonical Engineering Directives",
                "",
            ]
        )

        if context.rules:
            for r in context.rules:
                mandatory_str = " [MANDATORY]" if r.mandatory else ""
                lines.append(f"- **{r.title}** (`{r.id}`){mandatory_str}: {r.content}")
        else:
            lines.append("- (No canonical rules injected)")

        lines.extend(
            [
                "",
                "## Specification Template",
                "",
                "- Use `specs/spec-template.md` as the baseline template for new specifications.",
            ]
        )

        lines.append("")
        content = "\n".join(lines).strip() + "\n"
        return [
            AgentOutputArtifact.create(
                target_path=self.config_file_path,
                content=content,
                description=self.description,
            )
        ]
