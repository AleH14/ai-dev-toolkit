"""Unit and contract tests for AI agent integration adapters."""

import hashlib
from pathlib import Path

import pytest
from pydantic import ValidationError

from ai_dev_toolkit.adapters.antigravity import AntigravityAdapter
from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.claude import ClaudeAdapter
from ai_dev_toolkit.adapters.codex import CodexAdapter
from ai_dev_toolkit.adapters.copilot import CopilotAdapter
from ai_dev_toolkit.adapters.devin import DevinAdapter
from ai_dev_toolkit.adapters.models import (
    AdapterContext,
    AgentDefinition,
    AgentOutputArtifact,
)
from ai_dev_toolkit.adapters.registry import (
    AdapterNotFoundError,
    AdapterRegistry,
)
from ai_dev_toolkit.rules.definitions import CANONICAL_RULES


def test_agent_output_artifact_creation() -> None:
    """Verify AgentOutputArtifact computes SHA-256 hash properly."""
    content = "Hello, AI Agent!"
    expected_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    artifact = AgentOutputArtifact.create(
        target_path=Path("test.md"),
        content=content,
        description="Test file",
    )
    assert artifact.target_path == Path("test.md")
    assert artifact.content == content
    assert artifact.content_hash == expected_hash
    assert artifact.description == "Test file"


def test_models_forbid_extra() -> None:
    """Verify adapter models forbid extra fields."""
    with pytest.raises(ValidationError):
        AgentOutputArtifact(
            target_path=Path("test.md"),
            content="content",
            content_hash="hash",
            extra="disallowed",  # type: ignore[call-arg]
        )

    with pytest.raises(ValidationError):
        AdapterContext(
            project_name="test",
            extra_disallowed="fail",  # type: ignore[call-arg]
        )

    with pytest.raises(ValidationError):
        AgentDefinition(
            id="test",
            display_name="Test",
            config_file_path=Path("test.md"),
            description="desc",
            extra_field="fail",  # type: ignore[call-arg]
        )


def test_copilot_adapter_generation() -> None:
    """Verify CopilotAdapter generates .github/copilot-instructions.md."""
    adapter = CopilotAdapter()
    assert adapter.id == "copilot"
    assert adapter.config_file_path == Path(".github/copilot-instructions.md")
    assert adapter.target_files == [Path(".github/copilot-instructions.md")]

    context = AdapterContext(
        project_name="my-app",
        profiles=["python", "docker"],
        tools=["python", "uv", "docker"],
        rules=CANONICAL_RULES[:3],
    )
    artifacts = adapter.generate(context)
    assert len(artifacts) == 1
    artifact = artifacts[0]
    assert artifact.target_path == Path(".github/copilot-instructions.md")
    assert "GitHub Copilot Instructions for my-app" in artifact.content
    assert "python" in artifact.content
    assert "docker" in artifact.content
    assert "standards/modular-architecture" in artifact.content
    assert "{{" not in artifact.content
    assert "{%" not in artifact.content


def test_claude_adapter_generation() -> None:
    """Verify ClaudeAdapter generates CLAUDE.md with behavioral rules.

    The full `.claude/` tree is covered in tests/test_claude_adapter.py (SPEC-008).
    """
    adapter = ClaudeAdapter()
    assert adapter.id == "claude"
    assert adapter.config_file_path == Path("CLAUDE.md")
    assert adapter.target_files[0] == Path("CLAUDE.md")

    context = AdapterContext(
        project_name="service-x",
        profiles=["node"],
        tools=["node", "npm"],
        rules=CANONICAL_RULES[:2],
    )
    artifacts = adapter.generate(context)
    artifact = artifacts[0]
    assert artifact.target_path == Path("CLAUDE.md")
    assert "Project Instructions & Memory: service-x" in artifact.content
    assert "Never run `git commit`" in artifact.content
    assert "{{" not in artifact.content


def test_codex_adapter_generation() -> None:
    """Verify CodexAdapter generates .codex/instructions.md."""
    adapter = CodexAdapter()
    assert adapter.id == "codex"
    assert adapter.config_file_path == Path(".codex/instructions.md")
    assert adapter.target_files == [Path(".codex/instructions.md")]

    context = AdapterContext(
        project_name="ai-core",
        profiles=["python"],
        tools=["python", "uv"],
        rules=CANONICAL_RULES[:1],
    )
    artifacts = adapter.generate(context)
    assert len(artifacts) == 1
    artifact = artifacts[0]
    assert artifact.target_path == Path(".codex/instructions.md")
    assert "OpenAI Codex System Instructions: ai-core" in artifact.content
    assert "{{" not in artifact.content


def test_antigravity_adapter_generation() -> None:
    """Verify AntigravityAdapter generates AGENTS.md and partitioned rules."""
    adapter = AntigravityAdapter()
    assert adapter.id == "antigravity"
    assert adapter.autonomous is True
    assert adapter.config_file_path == Path("AGENTS.md")
    assert len(adapter.target_files) == 9

    context = AdapterContext(
        project_name="autonomous-app",
        profiles=["python", "cloud"],
        tools=["python", "docker", "git"],
        rules=CANONICAL_RULES,
    )
    artifacts = adapter.generate(context)
    assert len(artifacts) == 9

    paths = {a.target_path for a in artifacts}
    assert Path("AGENTS.md") in paths
    assert Path(".agent/rules/security.md") in paths
    assert Path(".agent/rules/git.md") in paths

    agents_md = next(a for a in artifacts if a.target_path == Path("AGENTS.md"))
    assert "Operational Guidelines: autonomous-app" in agents_md.content
    assert ".agent/rules/security.md" in agents_md.content
    assert "{{" not in agents_md.content

    security_rule = next(a for a in artifacts if a.target_path == Path(".agent/rules/security.md"))
    assert "Engineering Rules: SECURITY" in security_rule.content
    assert "security/least-privilege" in security_rule.content


def test_devin_adapter_generation() -> None:
    """Verify DevinAdapter generates .devin/instructions.md with guardrails."""
    adapter = DevinAdapter()
    assert adapter.id == "devin"
    assert adapter.autonomous is True
    assert adapter.config_file_path == Path(".devin/instructions.md")
    assert adapter.target_files == [Path(".devin/instructions.md")]

    context = AdapterContext(
        project_name="devin-service",
        profiles=["node"],
        tools=["node", "npm"],
        rules=CANONICAL_RULES[:3],
    )
    artifacts = adapter.generate(context)
    assert len(artifacts) == 1
    artifact = artifacts[0]
    assert artifact.target_path == Path(".devin/instructions.md")
    assert "Cognition Devin Playbook: devin-service" in artifact.content
    assert "Never Commit Without Consent" in artifact.content
    assert "{{" not in artifact.content


def test_adapter_registry_discovery() -> None:
    """Verify AdapterRegistry catalogs all 5 standard adapters."""
    registry = AdapterRegistry()
    definitions = registry.list_adapters()
    assert len(definitions) == 5
    ids = {d.id for d in definitions}
    assert ids == {"copilot", "claude", "codex", "antigravity", "devin"}

    copilot = registry.get_adapter("copilot")
    assert copilot.id == "copilot"

    with pytest.raises(AdapterNotFoundError, match="Unknown agent adapter"):
        registry.get_adapter("unknown-agent")


def test_adapter_registry_validation_and_conflicts() -> None:
    """Verify AdapterRegistry agent validation and path collision detection."""
    registry = AdapterRegistry()
    unknown = registry.validate_agent_ids(["copilot", "nonexistent"])
    assert unknown == ["nonexistent"]

    # Canonical 5 agents have zero path collisions
    conflicts = registry.detect_path_conflicts(
        ["copilot", "claude", "codex", "antigravity", "devin"]
    )
    assert conflicts == []

    # Test error on unknown agent during conflict check
    with pytest.raises(AdapterNotFoundError, match="Unknown agent adapters"):
        registry.detect_path_conflicts(["unknown"])


def test_adapter_registry_conflict_detection_custom() -> None:
    """Verify detecting overlapping target paths across conflicting custom adapters."""

    class MockAdapterA(BaseAgentAdapter):
        id = "mock-a"
        display_name = "Mock A"
        description = "Mock A"
        config_file_path = Path("shared/config.md")

        @property
        def target_files(self) -> list[Path]:
            return [self.config_file_path]

        def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
            return []

    class MockAdapterB(BaseAgentAdapter):
        id = "mock-b"
        display_name = "Mock B"
        description = "Mock B"
        config_file_path = Path("shared/config.md")

        @property
        def target_files(self) -> list[Path]:
            return [self.config_file_path]

        def generate(self, context: AdapterContext) -> list[AgentOutputArtifact]:
            return []

    custom_registry = AdapterRegistry(adapters=[MockAdapterA, MockAdapterB])
    conflicts = custom_registry.detect_path_conflicts(["mock-a", "mock-b"])
    assert len(conflicts) == 1
    assert "shared/config.md" in conflicts[0]


def test_all_adapters_reference_spec_template() -> None:
    """Verify every standard adapter references specs/spec-template.md."""
    registry = AdapterRegistry()
    context = AdapterContext(
        project_name="demo-app",
        profiles=["python"],
        tools=["python", "uv"],
        rules=CANONICAL_RULES[:1],
    )
    for definition in registry.list_adapters():
        adapter = registry.get_adapter(definition.id)
        artifacts = adapter.generate(context)
        assert any("specs/spec-template.md" in a.content for a in artifacts), definition.id
