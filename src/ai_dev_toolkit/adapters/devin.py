"""Cognition Devin integration adapter."""

from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact


class DevinAdapter(BaseAgentAdapter):
    """Adapter generating .devin/instructions.md for Cognition Devin."""

    id = "devin"
    display_name = "Cognition Devin"
    description = "Autonomous developer playbook and workspace setup for Devin"
    config_file_path = Path(".devin/instructions.md")
    autonomous = True

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths."""
        return [self.config_file_path]

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate Devin instructions playbook."""
        lines: list[str] = [
            f"# Cognition Devin Playbook: {context.project_name}",
            "",
            "Autonomous workspace setup and development guidelines for Devin sessions.",
            "",
            "---",
            "",
            "## Environment & Runtime Setup",
            "",
            "Before starting tasks, ensure all required environment toolchains are active:",
        ]

        if context.tools:
            for tool in context.tools:
                lines.append(f"- Verify tool: `{tool}`")
        else:
            lines.append("- Standard system environment")

        lines.extend(
            [
                "",
                "## Active Profiles",
                "",
            ]
        )
        if context.profiles:
            for p in context.profiles:
                lines.append(f"- Profile: **{p}**")
        else:
            lines.append("- Generic profile")

        lines.extend(
            [
                "",
                "## Safety & Autonomous Execution Guardrails",
                "",
                "1. **Never Commit Without Consent**: Do not invoke `git commit` or `git push`.",
                "2. **Hermetic Testing**: All modifications must be verified with automated tests.",
                "3. **Zero Secrets**: Never read, print, or commit private keys or credentials.",
                "",
                "## Canonical Engineering Directives",
                "",
            ]
        )

        if context.rules:
            for r in context.rules:
                lines.append(f"### {r.title} (`{r.id}`)")
                lines.append(f"{r.content}")
                lines.append("")
        else:
            lines.append("No custom engineering rules specified.")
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
