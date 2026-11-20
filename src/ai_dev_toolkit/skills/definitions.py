"""Standard procedural skill definitions."""

from ai_dev_toolkit.skills.models import SkillDefinition

_SDD_WORKFLOW = """\
# Specification-Driven Development

Follow this cycle for any new feature or behavior change. Do not skip phases.

## 1. Spec

- Create `specs/NNN-<feature-slug>/spec.md` from `specs/spec-template.md`.
- Describe the problem, user stories with acceptance scenarios, functional requirements,
  edge cases, out-of-scope items, and measurable success criteria.
- Mark every unresolved question explicitly. Do not guess requirements.
- Stop and get the spec reviewed before planning.

## 2. Plan

- Write `specs/NNN-<feature-slug>/plan.md`: affected modules, design decisions, risks.
- Prefer extending existing modules over adding new ones.

## 3. Tasks

- Write `specs/NNN-<feature-slug>/tasks.md`: ordered, small tasks with exact file paths.
- Put the test task for each user story before its implementation task.

## 4. Implement

- Work task by task. For each task: write the failing test, implement, run the suite.
- Mark tasks `[X]` in `tasks.md` as they complete.
- Run the full test, lint, and type-check gates before reporting the feature done.
"""

_DOCTOR_ENVIRONMENT = """\
# Environment Discovery & Doctor

Use this before starting work in a new checkout, or when a command fails because of a
missing or wrong tool version.

## Steps

1. Run `ai doctor` to audit toolchains, runtimes, package managers, and agent readiness.
2. For a single tool, run `ai doctor <tool>` (for example `ai doctor uv`).
3. Use `ai doctor --json` when you need to parse the result.
4. Report each missing or outdated tool with the exact install or upgrade command for the
   current OS. Do not install anything without the user's approval.
5. In CI, `ai doctor --strict` exits with code 3 if any required tool is missing.
"""

_GIT_WORKFLOW = """\
# Git & Conventional Commits Workflow

Use this when preparing commits or branches. Never commit, push, or open a pull request
unless the user explicitly asked for it.

## Before committing

1. Run `git status` and `git diff` to review every change.
2. Split unrelated changes into separate commits (atomic commits).
3. Run the project's test and lint gates. Do not commit failing code.
4. Never stage secrets: `.env`, credentials, keys, or tokens.

## Commit message

Use Conventional Commits: `<type>(<scope>): <description>`.

- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.
- Description: imperative mood, lowercase, no trailing period, at most 72 characters.
- Add a body only when the reason for the change is not obvious from the diff.

## Branches

- Work on a feature branch, not on `main`.
- Name branches after the spec when one exists, for example `008-claude-code-integration`.
"""

STANDARD_SKILLS: list[SkillDefinition] = [
    SkillDefinition(
        id="sdd-workflow",
        display_name="Specification-Driven Development",
        description=(
            "Procedural cycle for spec, plan, tasks, and implement. "
            "Use when starting a new feature or behavior change."
        ),
        supported_agents=["codex", "copilot", "claude"],
        instructions=_SDD_WORKFLOW,
    ),
    SkillDefinition(
        id="doctor-environment",
        display_name="Environment Discovery & Doctor",
        description=(
            "Diagnostic audit of toolchains, runtimes, and agent configurations. "
            "Use when setting up a checkout or when a tool is missing."
        ),
        supported_agents=["codex", "copilot", "claude"],
        instructions=_DOCTOR_ENVIRONMENT,
    ),
    SkillDefinition(
        id="git-workflow",
        display_name="Git & Conventional Commits Workflow",
        description=(
            "Automated branch hygiene and atomic commit validation. "
            "Use when preparing commits or branches."
        ),
        supported_agents=["codex", "copilot", "claude"],
        instructions=_GIT_WORKFLOW,
    ),
]
