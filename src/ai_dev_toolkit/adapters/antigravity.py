"""Google Antigravity integration adapter."""

from collections import defaultdict
from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact
from ai_dev_toolkit.rules.models import Rule, RuleDomain


class AntigravityAdapter(BaseAgentAdapter):
    """Adapter generating AGENTS.md and partitioned .agent/rules/ for Google Antigravity."""

    id = "antigravity"
    display_name = "Google Antigravity"
    description = "Operational guidelines and domain rules for Google Antigravity agents"
    config_file_path = Path("AGENTS.md")
    autonomous = True

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths."""
        paths = [self.config_file_path]
        for domain in RuleDomain:
            paths.append(Path(f".agent/rules/{domain.value}.md"))
        return paths

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate Antigravity AGENTS.md and .agent/rules/*.md files."""
        artifacts: list[AgentOutputArtifact] = []

        # 1. Generate top-level AGENTS.md
        agents_md_lines = [
            f"# Operational Guidelines: {context.project_name}",
            "",
            "Autonomous coding agents operating on this repository must strictly adhere to",
            "the architectural boundaries, tool expectations, and domain rules defined herein.",
            "",
            "---",
            "",
            "## Active Technology Profiles",
            "",
        ]

        if context.profiles:
            for p in context.profiles:
                agents_md_lines.append(f"- **{p}**")
        else:
            agents_md_lines.append("- (No profiles specified)")

        agents_md_lines.extend(
            [
                "",
                "## Toolchain & Runtime Environment",
                "",
            ]
        )
        if context.tools:
            for tool in context.tools:
                agents_md_lines.append(f"- `{tool}`")
        else:
            agents_md_lines.append("- (No external tools declared)")

        agents_md_lines.extend(
            [
                "",
                "## Autonomous Agent Guardrails",
                "",
                "- **Non-Destructive**: Never delete or rewrite code without validation.",
                "- **Permission Boundary**: Never commit, push, or open PRs without consent.",
                "- **Doc Integrity**: Maintain existing comments and docstrings in files.",
                "",
                "## Partitioned Engineering Rules",
                "",
                "Domain-specific engineering directives are partitioned under `.agent/rules/`:",
                "",
            ]
        )

        # Group rules by domain
        domain_rules: dict[str, list[Rule]] = defaultdict(list)
        for r in context.rules:
            domain_rules[r.domain.value].append(r)

        for domain in RuleDomain:
            rules = domain_rules.get(domain.value, [])
            rule_count_str = f"{len(rules)} rules" if rules else "default directives"
            rel_link = f".agent/rules/{domain.value}.md"
            agents_md_lines.append(f"- [`{rel_link}`]({rel_link}) ({rule_count_str})")

        agents_md_lines.extend(
            [
                "",
                "## Specification Template",
                "",
                "When authoring a new feature, service, or technical story specification, "
                "use [`specs/spec-template.md`](specs/spec-template.md) as the baseline.",
            ]
        )

        agents_md_content = "\n".join(agents_md_lines).strip() + "\n"
        artifacts.append(
            AgentOutputArtifact.create(
                target_path=self.config_file_path,
                content=agents_md_content,
                description="Top-level operational guidelines for Antigravity agents",
            )
        )

        # 2. Generate partitioned .agent/rules/{domain}.md
        for domain in RuleDomain:
            rule_path = Path(f".agent/rules/{domain.value}.md")
            rules = domain_rules.get(domain.value, [])

            rule_lines = [
                f"# Engineering Rules: {domain.value.upper()}",
                "",
                (
                    f"Canonical directives for domain `{domain.value}` in project "
                    f"**{context.project_name}**."
                ),
                "",
                "---",
                "",
            ]

            if rules:
                for r in rules:
                    rule_lines.append(f"## {r.title} (`{r.id}`)")
                    rule_lines.append(f"- **Domain**: `{r.domain.value}`")
                    rule_lines.append(f"- **Mandatory**: {r.mandatory}")
                    rule_lines.append(f"- **Tags**: {', '.join(r.tags)}")
                    rule_lines.append("")
                    rule_lines.append(r.content)
                    rule_lines.append("")
            else:
                rule_lines.append(f"No custom rules defined for `{domain.value}` domain.")
                rule_lines.append("")

            rule_content = "\n".join(rule_lines).strip() + "\n"
            artifacts.append(
                AgentOutputArtifact.create(
                    target_path=rule_path,
                    content=rule_content,
                    description=f"Antigravity domain rules for {domain.value}",
                )
            )

        return artifacts
