"""Canonical engineering rule definitions across 8 standardized domains."""

from ai_dev_toolkit.rules.models import Rule, RuleDomain

CANONICAL_RULES: list[Rule] = [
    # 1. CORE
    Rule(
        id="core/scope-adherence",
        domain=RuleDomain.CORE,
        title="Task Scope Adherence",
        content=(
            "Operate strictly within defined task scope and requirements. "
            "Do not introduce speculative features, refactors, or unrequested dependencies."
        ),
        tags=["core", "scope"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="core/non-destructive-defaults",
        domain=RuleDomain.CORE,
        title="Non-Destructive Operations",
        content=(
            "Never overwrite or delete existing code, configs, or data without validation "
            "and confirmation. Preserve existing implementations unless explicitly "
            "asked to replace."
        ),
        tags=["core", "safety"],
        version="1.0.0",
        mandatory=True,
    ),
    # 2. STANDARDS
    Rule(
        id="standards/modular-architecture",
        domain=RuleDomain.STANDARDS,
        title="Modular Architecture & Separation of Concerns",
        content=(
            "Enforce unidirectional dependencies and high cohesion across modules. "
            "Decouple business logic from external interfaces and presentation layers."
        ),
        tags=["standards", "architecture"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="standards/cross-platform-hygiene",
        domain=RuleDomain.STANDARDS,
        title="Cross-Platform Path & Environment Hygiene",
        content=(
            "Use pathlib.Path and OS-agnostic APIs. "
            "Never hardcode POSIX ('/') or Windows ('\\\\') separators in file path operations."
        ),
        tags=["standards", "cross-platform"],
        version="1.0.0",
        mandatory=True,
    ),
    # 3. GIT
    Rule(
        id="git/conventional-commits",
        domain=RuleDomain.GIT,
        title="Conventional Commits Specification",
        content=(
            "All commit messages MUST follow Conventional Commits format: "
            "<type>(<scope>): <description>. Types include feat, fix, docs, refactor, test, chore."
        ),
        tags=["git", "standards"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="git/atomic-commits",
        domain=RuleDomain.GIT,
        title="Atomic Commits",
        content=(
            "Keep commits small, cohesive, and focused on a single change. "
            "Never bundle unrelated refactors, bug fixes, and feature additions into "
            "a single commit."
        ),
        tags=["git", "hygiene"],
        version="1.0.0",
        mandatory=True,
    ),
    # 4. SECURITY
    Rule(
        id="security/no-hardcoded-secrets",
        domain=RuleDomain.SECURITY,
        title="No Hardcoded Secrets",
        content=(
            "Never hardcode credentials, API keys, tokens, or private certificates in code. "
            "Use environment variables or secure secret managers."
        ),
        tags=["security", "credentials"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="security/least-privilege",
        domain=RuleDomain.SECURITY,
        title="Principle of Least Privilege",
        content=(
            "Grant and request only the minimum required file system, network, "
            "and execution permissions."
        ),
        tags=["security", "permissions"],
        version="1.0.0",
        mandatory=True,
    ),
    # 5. TESTING
    Rule(
        id="testing/strict-tdd",
        domain=RuleDomain.TESTING,
        title="Test-Driven Development (TDD)",
        content=(
            "Write failing contract and unit tests before writing production implementation. "
            "Ensure tests fail first, then write minimal code to make them pass."
        ),
        tags=["testing", "tdd"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="testing/hermetic-tests",
        domain=RuleDomain.TESTING,
        title="Hermetic & Deterministic Tests",
        content=(
            "Tests must run in isolated environments without external network access, "
            "uncontrolled clock skew, or leaked side effects."
        ),
        tags=["testing", "isolation"],
        version="1.0.0",
        mandatory=True,
    ),
    # 6. DOCUMENTATION
    Rule(
        id="documentation/living-docs",
        domain=RuleDomain.DOCUMENTATION,
        title="Living Documentation",
        content=(
            "Keep technical documentation, architecture specifications, and API contracts "
            "synchronized with code changes in real time."
        ),
        tags=["documentation", "architecture"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="documentation/practical-examples",
        domain=RuleDomain.DOCUMENTATION,
        title="Practical Examples & Usage Guides",
        content=(
            "Provide realistic, tested, copy-pasteable command examples and quickstart scenarios."
        ),
        tags=["documentation", "examples"],
        version="1.0.0",
        mandatory=True,
    ),
    # 7. COMMUNICATION
    Rule(
        id="communication/concise-responses",
        domain=RuleDomain.COMMUNICATION,
        title="Concise & Actionable Communication",
        content=(
            "Keep explanations concise, structured, and focused on actionable technical facts."
        ),
        tags=["communication", "clarity"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="communication/explicit-assumptions",
        domain=RuleDomain.COMMUNICATION,
        title="Explicit Assumptions",
        content=(
            "State all architectural and behavioral assumptions explicitly rather than making "
            "silent inferences on ambiguous requirements."
        ),
        tags=["communication", "transparency"],
        version="1.0.0",
        mandatory=True,
    ),
    # 8. AGENT BEHAVIOR
    Rule(
        id="agent_behavior/no-unprompted-commits",
        domain=RuleDomain.AGENT_BEHAVIOR,
        title="No Unprompted Git Commits",
        content=(
            "Never execute git commit, git push, or PR creation without explicit user instruction."
        ),
        tags=["agent_behavior", "governance"],
        version="1.0.0",
        mandatory=True,
    ),
    Rule(
        id="agent_behavior/preserve-comments",
        domain=RuleDomain.AGENT_BEHAVIOR,
        title="Preserve Comments & Annotations",
        content=(
            "Maintain documentation integrity. Preserve all existing comments and docstrings "
            "unrelated to the specific requested modifications."
        ),
        tags=["agent_behavior", "code-integrity"],
        version="1.0.0",
        mandatory=True,
    ),
]
