"""GitHub Copilot integration adapter."""

from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact
from ai_dev_toolkit.rules.models import Rule


class CopilotAdapter(BaseAgentAdapter):
    """Adapter generating .github/copilot-instructions.md for GitHub Copilot."""

    id = "copilot"
    display_name = "GitHub Copilot"
    description = "Native repository instructions for GitHub Copilot"
    config_file_path = Path(".github/copilot-instructions.md")
    autonomous = False

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths."""
        return [self.config_file_path]

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate Copilot instructions file."""
        lines: list[str] = [
            f"# GitHub Copilot Instructions for {context.project_name}",
            "",
            "This repository adheres to standardized engineering guidelines.",
            "Always follow these instructions when generating or modifying code.",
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
                "## Verified Toolchain & Runtimes",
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
                "## Canonical Engineering Directives",
                "",
            ]
        )
        if context.rules:
            # Group by domain
            domains: dict[str, list[Rule]] = {}
            for r in context.rules:
                domains.setdefault(r.domain.value, []).append(r)

            for domain, rules in sorted(domains.items()):
                lines.append(f"### Domain: {domain.upper()}")
                for r in rules:
                    lines.append(f"- **{r.title}** (`{r.id}`): {r.content}")
                lines.append("")
        else:
            lines.append("- (No canonical rules injected)")
            lines.append("")

        lines.extend(
            [
                "## Cross-Platform Path Hygiene",
                "",
                "- Always use platform-agnostic path libraries (e.g. `pathlib.Path`).",
                "- Never hardcode POSIX ('/') or Windows ('\\\\') separators in file paths.",
                "",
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
