"""Claude Code integration adapter.

Generates `CLAUDE.md` plus a native `.claude/` tree (SPEC-008):
settings with enforced permissions, per-domain rules, skills, and project subagents.
"""

import json
from collections import defaultdict
from pathlib import Path

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.claude_assets import (
    CLAUDE_PERMISSIONS,
    CLAUDE_SETTINGS_SCHEMA,
    CLAUDE_SUBAGENTS,
    ClaudeSubagent,
)
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact
from ai_dev_toolkit.rules.models import Rule, RuleDomain
from ai_dev_toolkit.skills.definitions import STANDARD_SKILLS
from ai_dev_toolkit.skills.models import SkillDefinition

CLAUDE_DIR = Path(".claude")
SETTINGS_PATH = CLAUDE_DIR / "settings.json"


def _rule_path(domain: RuleDomain) -> Path:
    return CLAUDE_DIR / "rules" / f"{domain.value}.md"


def _skill_path(skill: SkillDefinition) -> Path:
    return CLAUDE_DIR / "skills" / skill.id / "SKILL.md"


def _agent_path(agent: ClaudeSubagent) -> Path:
    return CLAUDE_DIR / "agents" / f"{agent.name}.md"


def _finish(lines: list[str]) -> str:
    return "\n".join(lines).strip() + "\n"


class ClaudeAdapter(BaseAgentAdapter):
    """Adapter generating CLAUDE.md and the `.claude/` directory for Claude Code."""

    id = "claude"
    display_name = "Claude Code"
    description = "Project memory and operational instructions for Claude Code"
    config_file_path = Path("CLAUDE.md")
    autonomous = False

    @staticmethod
    def _skills() -> list[SkillDefinition]:
        return [s for s in STANDARD_SKILLS if "claude" in s.supported_agents]

    @property
    def target_files(self) -> list[Path]:
        """Return list of target file paths, in generation order."""
        return [
            self.config_file_path,
            SETTINGS_PATH,
            *(_rule_path(d) for d in RuleDomain),
            *(_skill_path(s) for s in self._skills()),
            *(_agent_path(a) for a in CLAUDE_SUBAGENTS),
        ]

    def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
        """Generate CLAUDE.md and all `.claude/` artifacts."""
        domain_rules: dict[RuleDomain, list[Rule]] = defaultdict(list)
        for r in context.rules:
            domain_rules[r.domain].append(r)

        artifacts = [
            self._claude_md(context, domain_rules),
            self._settings(),
        ]
        artifacts.extend(self._rules_file(context, d, domain_rules.get(d, [])) for d in RuleDomain)
        artifacts.extend(self._skill_file(s) for s in self._skills())
        artifacts.extend(self._agent_file(a) for a in CLAUDE_SUBAGENTS)
        return artifacts

    def _claude_md(
        self, context: AdapterContext, domain_rules: dict[RuleDomain, list[Rule]]
    ) -> AgentOutputArtifact:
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
            lines.extend(f"- **{p}**" for p in context.profiles)
        else:
            lines.append("- (No profiles specified)")

        lines.extend(["", "## Required Toolchain", ""])
        if context.tools:
            lines.extend(f"- `{tool}`" for tool in context.tools)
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
                f"These boundaries are enforced by `permissions` in `{SETTINGS_PATH.as_posix()}`.",
                "",
                "## Canonical Engineering Rules",
                "",
                "Rules are partitioned by domain and loaded automatically from `.claude/rules/`:",
                "",
            ]
        )
        for domain in RuleDomain:
            rules = domain_rules.get(domain, [])
            count = f"{len(rules)} rules" if rules else "no custom rules"
            rel = _rule_path(domain).as_posix()
            lines.append(f"- [`{rel}`]({rel}) ({count})")

        lines.extend(["", "## Skills", ""])
        for skill in self._skills():
            rel = _skill_path(skill).as_posix()
            lines.append(f"- [`{skill.id}`]({rel}): {skill.description}")

        lines.extend(["", "## Subagents", ""])
        for agent in CLAUDE_SUBAGENTS:
            rel = _agent_path(agent).as_posix()
            lines.append(f"- [`{agent.name}`]({rel}): {agent.description}")

        lines.extend(
            [
                "",
                "## Specification Template",
                "",
                "- Use `specs/spec-template.md` as the baseline template for new specifications.",
            ]
        )
        return AgentOutputArtifact.create(
            target_path=self.config_file_path,
            content=_finish(lines),
            description=self.description,
        )

    def _settings(self) -> AgentOutputArtifact:
        data = {
            "$schema": CLAUDE_SETTINGS_SCHEMA,
            "permissions": {key: list(values) for key, values in CLAUDE_PERMISSIONS.items()},
        }
        return AgentOutputArtifact.create(
            target_path=SETTINGS_PATH,
            content=json.dumps(data, indent=2) + "\n",
            description="Shared Claude Code settings with enforced permissions",
        )

    def _rules_file(
        self, context: AdapterContext, domain: RuleDomain, rules: list[Rule]
    ) -> AgentOutputArtifact:
        lines = [
            f"# Engineering Rules: {domain.value.upper()}",
            "",
            (
                f"Canonical directives for domain `{domain.value}` in project "
                f"**{context.project_name}**."
            ),
            "",
        ]
        if rules:
            for r in rules:
                mandatory = " [MANDATORY]" if r.mandatory else ""
                lines.extend([f"## {r.title} (`{r.id}`){mandatory}", "", r.content, ""])
        else:
            lines.append(f"No custom rules defined for `{domain.value}` domain.")
        return AgentOutputArtifact.create(
            target_path=_rule_path(domain),
            content=_finish(lines),
            description=f"Claude Code rules for domain {domain.value}",
        )

    def _skill_file(self, skill: SkillDefinition) -> AgentOutputArtifact:
        lines = [
            "---",
            f"name: {skill.id}",
            f"description: {skill.description}",
            "---",
            "",
            skill.instructions.strip(),
        ]
        return AgentOutputArtifact.create(
            target_path=_skill_path(skill),
            content=_finish(lines),
            description=f"Claude Code skill: {skill.display_name}",
        )

    def _agent_file(self, agent: ClaudeSubagent) -> AgentOutputArtifact:
        lines = [
            "---",
            f"name: {agent.name}",
            f"description: {agent.description}",
            f"tools: {', '.join(agent.tools)}",
            "---",
            "",
            agent.prompt.strip(),
        ]
        return AgentOutputArtifact.create(
            target_path=_agent_path(agent),
            content=_finish(lines),
            description=f"Claude Code subagent: {agent.name}",
        )
