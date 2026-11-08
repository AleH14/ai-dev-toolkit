"""Standard procedural skill definitions."""

from ai_dev_toolkit.skills.models import SkillDefinition

STANDARD_SKILLS: list[SkillDefinition] = [
    SkillDefinition(
        id="sdd-workflow",
        display_name="Specification-Driven Development",
        description="Procedural cycle for spec, plan, tasks, and implement",
        supported_agents=["codex", "copilot", "claude"],
    ),
    SkillDefinition(
        id="doctor-environment",
        display_name="Environment Discovery & Doctor",
        description="Diagnostic audit of toolchains, runtimes, and agent configurations",
        supported_agents=["codex", "copilot", "claude"],
    ),
    SkillDefinition(
        id="git-workflow",
        display_name="Git & Conventional Commits Workflow",
        description="Automated branch hygiene and atomic commit validation",
        supported_agents=["codex", "copilot", "claude"],
    ),
]

