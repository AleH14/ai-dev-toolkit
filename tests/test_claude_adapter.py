"""Tests for the native Claude Code integration (SPEC-008)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_dev_toolkit.adapters.claude import ClaudeAdapter
from ai_dev_toolkit.adapters.claude_assets import CLAUDE_SUBAGENTS
from ai_dev_toolkit.adapters.definitions import STANDARD_AGENTS
from ai_dev_toolkit.adapters.models import AdapterContext, AgentOutputArtifact
from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.init.models import InitOptions, SyncManifest
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.rules.definitions import CANONICAL_RULES
from ai_dev_toolkit.rules.models import RuleDomain
from ai_dev_toolkit.skills.definitions import STANDARD_SKILLS
from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import SyncOptions


def _context(rules: bool = True) -> AdapterContext:
    return AdapterContext(
        project_name="service-x",
        profiles=["python"],
        tools=["python", "uv"],
        rules=list(CANONICAL_RULES) if rules else [],
    )


def _by_path(context: AdapterContext | None = None) -> dict[Path, AgentOutputArtifact]:
    artifacts = ClaudeAdapter().generate(context or _context())
    return {a.target_path: a for a in artifacts}


def _frontmatter(content: str) -> dict[str, str]:
    assert content.startswith("---\n")
    block = content.split("---\n", 2)[1]
    result: dict[str, str] = {}
    for line in block.strip().splitlines():
        key, _, value = line.partition(":")
        result[key.strip()] = value.strip()
    return result


# --- US1: modular rules & slim CLAUDE.md ---------------------------------------------


def test_rules_partitioned_per_domain() -> None:
    files = _by_path()
    for domain in RuleDomain:
        path = Path(f".claude/rules/{domain.value}.md")
        assert path in files
        content = files[path].content
        for rule in CANONICAL_RULES:
            if rule.domain == domain:
                assert f"`{rule.id}`" in content
                assert rule.content in content
            else:
                assert f"`{rule.id}`" not in content


def test_empty_domain_has_placeholder() -> None:
    files = _by_path(_context(rules=False))
    content = files[Path(".claude/rules/git.md")].content
    assert "No custom rules defined" in content


def test_claude_md_is_slim_index() -> None:
    content = _by_path()[Path("CLAUDE.md")].content
    assert "Project Instructions & Memory: service-x" in content
    assert "Never run `git commit`" in content
    assert "specs/spec-template.md" in content
    assert ".claude/rules/security.md" in content
    assert ".claude/skills/sdd-workflow/SKILL.md" in content
    assert ".claude/agents/code-reviewer.md" in content
    for rule in CANONICAL_RULES:
        assert rule.content not in content


# --- US2: settings.json --------------------------------------------------------------


def test_settings_json_permissions() -> None:
    files = _by_path()
    data = json.loads(files[Path(".claude/settings.json")].content)
    assert "$schema" in data
    perms = data["permissions"]
    assert {"Bash(git status)", "Bash(git diff:*)", "Bash(git log:*)"} <= set(perms["allow"])
    assert {"Bash(git commit:*)", "Bash(git push:*)", "Bash(gh pr create:*)"} <= set(perms["ask"])
    assert {
        "Bash(git push --force:*)",
        "Read(./.env)",
        "Read(./.env.*)",
        "Read(./secrets/**)",
    } <= set(perms["deny"])
    assert Path(".claude/settings.local.json") not in files


def test_generation_is_deterministic() -> None:
    first = {p: a.content_hash for p, a in _by_path().items()}
    second = {p: a.content_hash for p, a in _by_path().items()}
    assert first == second
    assert _by_path()[Path(".claude/settings.json")].content.endswith("}\n")


# --- US3: skills ---------------------------------------------------------------------


def test_skills_generated_for_claude() -> None:
    files = _by_path()
    claude_skills = [s for s in STANDARD_SKILLS if "claude" in s.supported_agents]
    assert claude_skills
    for skill in claude_skills:
        path = Path(f".claude/skills/{skill.id}/SKILL.md")
        assert path in files
        content = files[path].content
        meta = _frontmatter(content)
        assert meta["name"] == skill.id
        assert meta["description"] == skill.description
        body = content.split("---\n", 2)[2].strip()
        assert body
        assert skill.instructions.strip() in content


def test_all_standard_skills_have_instructions() -> None:
    for skill in STANDARD_SKILLS:
        assert skill.instructions.strip(), skill.id


def test_skill_without_claude_support_is_skipped(monkeypatch: pytest.MonkeyPatch) -> None:
    from ai_dev_toolkit.adapters import claude as claude_module
    from ai_dev_toolkit.skills.models import SkillDefinition

    other = SkillDefinition(
        id="codex-only",
        display_name="Codex Only",
        description="Not for Claude",
        supported_agents=["codex"],
        instructions="Do codex things.",
    )
    monkeypatch.setattr(claude_module, "STANDARD_SKILLS", [*STANDARD_SKILLS, other])
    adapter = claude_module.ClaudeAdapter()
    paths = {a.target_path for a in adapter.generate(_context())}
    assert Path(".claude/skills/codex-only/SKILL.md") not in paths
    assert Path(".claude/skills/codex-only/SKILL.md") not in adapter.target_files


# --- US4: subagents ------------------------------------------------------------------


def test_subagents_generated() -> None:
    files = _by_path()
    reviewer = files[Path(".claude/agents/code-reviewer.md")].content
    writer = files[Path(".claude/agents/spec-writer.md")].content

    reviewer_meta = _frontmatter(reviewer)
    assert reviewer_meta["name"] == "code-reviewer"
    assert reviewer_meta["description"]
    tools = {t.strip() for t in reviewer_meta["tools"].split(",")}
    assert tools
    assert not tools & {"Edit", "Write", "NotebookEdit"}
    assert ".claude/rules/" in reviewer

    writer_meta = _frontmatter(writer)
    assert writer_meta["name"] == "spec-writer"
    assert "specs/spec-template.md" in writer


def test_subagent_names_unique() -> None:
    names = [a.name for a in CLAUDE_SUBAGENTS]
    assert len(names) == len(set(names))


# --- Integration ---------------------------------------------------------------------


def test_target_files_match_generated_paths() -> None:
    adapter = ClaudeAdapter()
    generated = [a.target_path for a in adapter.generate(_context())]
    assert generated == adapter.target_files
    assert len(generated) == 15
    for art in adapter.generate(_context()):
        assert "{{" not in art.content
        assert "{%" not in art.content


def test_standard_agents_metadata_matches_adapter() -> None:
    claude_def = next(d for d in STANDARD_AGENTS if d.id == "claude")
    assert claude_def.target_files == ClaudeAdapter().target_files


def test_no_path_conflicts_across_all_agents() -> None:
    registry = AdapterRegistry()
    ids = [d.id for d in registry.list_adapters()]
    assert registry.detect_path_conflicts(ids) == []


def test_init_creates_claude_tree_and_sync_is_clean(tmp_path: Path) -> None:
    target = tmp_path / "proj"
    InitOrchestrator().initialize(
        InitOptions(
            target_dir=target,
            project_name="proj",
            profiles=["python"],
            agents=["claude"],
        )
    )
    for rel in ClaudeAdapter().target_files:
        assert (target / rel).is_file(), rel

    manifest = SyncManifest.model_validate_json(
        (target / ".ai" / "sync-manifest.json").read_text(encoding="utf-8")
    )
    assert ".claude/settings.json" in {Path(p).as_posix() for p in manifest.files}

    report = SyncEngine().synchronize(SyncOptions(target_dir=target, check_only=True))
    assert report.is_in_sync
