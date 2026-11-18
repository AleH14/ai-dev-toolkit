"""OpenAI Codex integration adapter."""

from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact


class CodexAdapter(BaseAgentAdapter):
    """Adapter generating .codex/instructions.md for OpenAI Codex."""

    id = "codex"
    display_name = "OpenAI Codex"
    description = "Configuration and instructions for OpenAI Codex"
    config_file_path = Path(".codex/instructions.md")
    autonomous = False

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths."""
        return [self.config_file_path]

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate Codex instructions file."""
        lines: list[str] = [
            f"# OpenAI Codex System Instructions: {context.project_name}",
            "",
            "## Architecture & Profiles",
            "",
        ]

        if context.profiles:
            for p in context.profiles:
                lines.append(f"- Profile: `{p}`")
        else:
            lines.append("- Profile: generic")

        lines.extend(
            [
                "",
                "## Tooling Environment",
                "",
            ]
        )
        if context.tools:
            for tool in context.tools:
                lines.append(f"- Tool: `{tool}`")
        else:
            lines.append("- Tool: default")

        lines.extend(
            [
                "",
                "## Mandatory Engineering Guidelines",
                "",
            ]
        )
        if context.rules:
            for r in context.rules:
                lines.append(f"### {r.title}")
                lines.append(f"- ID: `{r.id}`")
                lines.append(f"- Domain: `{r.domain.value}`")
                lines.append(f"- Directive: {r.content}")
                lines.append("")
        else:
            lines.append("- No custom rules configured.")
            lines.append("")

        lines.extend(
            [
                "## Specification Template",
                "",
                "- Use `specs/spec-template.md` as the baseline template for new specifications.",
                "",
            ]
        )

        content = "\n".join(lines).strip() + "\n"
        return [
            AgentOutputArtifact.create(
                target_path=self.config_file_path,
                content=content,
                description=self.description,
            )
        ]
