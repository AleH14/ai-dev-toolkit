"""Standard technology profile definitions."""

from ai_dev_toolkit.profiles.models import TechnologyProfile

STANDARD_PROFILES: list[TechnologyProfile] = [
    TechnologyProfile(
        name="python",
        display_name="Python",
        description="Python ecosystem standards (uv, pytest, ruff, mypy)",
        extends=[],
        included_rules=[
            "standards/modular-architecture",
            "standards/cross-platform-hygiene",
            "testing/strict-tdd",
        ],
        required_tools=["python", "uv"],
        default_templates=["AGENTS.md.j2", "README.md.j2", "SPEC.md.j2"],
        suggested_skills=["sdd-workflow"],
    ),
    TechnologyProfile(
        name="node",
        display_name="Node.js",
        description="Node.js & TypeScript ecosystem standards (node, npm)",
        extends=[],
        included_rules=[
            "standards/modular-architecture",
            "standards/cross-platform-hygiene",
            "testing/strict-tdd",
        ],
        required_tools=["node", "npm"],
        default_templates=["AGENTS.md.j2", "README.md.j2", "SPEC.md.j2"],
        suggested_skills=["sdd-workflow"],
    ),
    TechnologyProfile(
        name="docker",
        display_name="Docker",
        description="Containerization standards (docker, docker compose)",
        extends=[],
        included_rules=[
            "security/least-privilege",
            "security/no-hardcoded-secrets",
        ],
        required_tools=["docker"],
        default_templates=["AGENTS.md.j2", "README.md.j2", "SPEC.md.j2"],
        suggested_skills=["sdd-workflow"],
    ),
    TechnologyProfile(
        name="cloud",
        display_name="Cloud & Infrastructure",
        description="Cloud and Infrastructure as Code standards",
        extends=["docker"],
        included_rules=[
            "security/least-privilege",
            "security/no-hardcoded-secrets",
        ],
        required_tools=["docker", "git"],
        default_templates=["AGENTS.md.j2", "ARCHITECTURE.md.j2", "README.md.j2", "SPEC.md.j2"],
        suggested_skills=["sdd-workflow"],
    ),
    TechnologyProfile(
        name="ml",
        display_name="Machine Learning",
        description="Machine learning, AI modeling, and data science workflows",
        extends=["python"],
        included_rules=[
            "testing/hermetic-tests",
            "standards/cross-platform-hygiene",
        ],
        required_tools=["python", "uv"],
        default_templates=["AGENTS.md.j2", "README.md.j2", "SPEC.md.j2"],
        suggested_skills=["sdd-workflow"],
    ),
]
