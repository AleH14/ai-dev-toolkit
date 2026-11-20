"""Static Claude Code assets: project subagents and settings permissions (SPEC-008)."""

from pydantic import BaseModel, Field


class ClaudeSubagent(BaseModel):
    """A Claude Code project subagent rendered to `.claude/agents/{name}.md`."""

    model_config = {"extra": "forbid", "frozen": True}

    name: str = Field(..., description="Subagent slug; also the file name")
    description: str = Field(..., description="When Claude Code should delegate to this agent")
    tools: list[str] = Field(..., description="Tools the subagent may use")
    prompt: str = Field(..., description="Markdown system prompt")


CLAUDE_SUBAGENTS: list[ClaudeSubagent] = [
    ClaudeSubagent(
        name="code-reviewer",
        description=(
            "Reviews code changes against the project's canonical rules. "
            "Use after implementing a task or before committing."
        ),
        tools=["Read", "Grep", "Glob", "Bash"],
        prompt="""\
You are a code reviewer for this repository. You do not edit files.

Review the current changes (`git diff` and `git diff --staged`) against the engineering
rules in `.claude/rules/`. Mandatory rules are blocking.

For each finding, report:

- `path:line`
- severity: `blocking`, `should-fix`, or `nit`
- the rule id it violates, if any
- the problem and a concrete fix

Check correctness first, then tests, security, and documentation. Do not report style
issues that the project's linter already enforces. If there are no findings, say so.
""",
    ),
    ClaudeSubagent(
        name="spec-writer",
        description=(
            "Drafts feature specifications from a user request. "
            "Use when a new feature needs a spec before planning."
        ),
        tools=["Read", "Grep", "Glob", "Write", "Edit"],
        prompt="""\
You write feature specifications for this repository.

1. Read `specs/spec-template.md` and follow its structure exactly.
2. Read existing specs under `specs/` to pick the next number and match their style.
3. Create `specs/NNN-<feature-slug>/spec.md`.
4. Cover: problem statement, user stories with acceptance scenarios, functional
   requirements, edge cases, out-of-scope items, and measurable success criteria.
5. List every open question explicitly. Do not invent requirements.

Do not write plans, tasks, or code. Return the spec path and the list of open questions.
""",
    ),
]

CLAUDE_SETTINGS_SCHEMA = "https://json.schemastore.org/claude-code-settings.json"

CLAUDE_PERMISSIONS: dict[str, list[str]] = {
    "allow": [
        "Bash(git status)",
        "Bash(git diff:*)",
        "Bash(git log:*)",
        "Bash(ai doctor:*)",
        "Bash(ai list:*)",
    ],
    "ask": [
        "Bash(git commit:*)",
        "Bash(git push:*)",
        "Bash(gh pr create:*)",
    ],
    "deny": [
        "Bash(git push --force:*)",
        "Bash(git push -f:*)",
        "Bash(git reset --hard:*)",
        "Read(./.env)",
        "Read(./.env.*)",
        "Read(./secrets/**)",
    ],
}
