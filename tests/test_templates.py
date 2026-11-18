"""Unit and contract tests for Jinja2 template rendering engine."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from ai_dev_toolkit.rules.definitions import CANONICAL_RULES
from ai_dev_toolkit.templates.engine import (
    CANONICAL_BLUEPRINTS,
    TemplateEngine,
    TemplateError,
    TemplateNotFoundError,
)
from ai_dev_toolkit.templates.models import RenderContext, TemplateDefinition


def test_canonical_blueprints_list() -> None:
    """Verify all 6 canonical blueprints are cataloged."""
    engine = TemplateEngine()
    blueprints = engine.list_blueprints()
    assert len(blueprints) == 6
    names = {b.name for b in blueprints}
    assert names == {
        "AGENTS.md.j2",
        "SPEC.md.j2",
        "PLAN.md.j2",
        "ARCHITECTURE.md.j2",
        "TASK.md.j2",
        "README.md.j2",
    }


def test_template_models_forbid_extra() -> None:
    """Verify Template models forbid extra fields."""
    with pytest.raises(ValidationError):
        TemplateDefinition(
            name="test.j2",
            target_relative_path=Path("test.md"),
            extra="disallowed",  # type: ignore[call-arg]
        )


def test_render_canonical_blueprints_clean() -> None:
    """Verify all 6 canonical blueprints render without raw Jinja markers."""
    engine = TemplateEngine()
    context = RenderContext(
        project_name="demo-service",
        profiles=["python", "docker"],
        tools=["python", "uv", "docker"],
        agents=["copilot", "claude"],
        rules=CANONICAL_RULES[:3],
    )

    for blueprint in CANONICAL_BLUEPRINTS:
        rendered = engine.render_template(blueprint.name, context)
        assert len(rendered) > 0
        assert "demo-service" in rendered
        assert "{{" not in rendered
        assert "{%" not in rendered


def test_render_template_not_found() -> None:
    """Verify requesting non-existent template raises TemplateNotFoundError."""
    engine = TemplateEngine()
    context = RenderContext(project_name="demo")
    with pytest.raises(TemplateNotFoundError, match="Template 'missing.j2' not found"):
        engine.render_template("missing.j2", context)


def test_render_strict_undefined_error(tmp_path: Path) -> None:
    """Verify accessing an undefined variable in a template raises TemplateError."""
    custom_template = tmp_path / "bad.j2"
    custom_template.write_text("Hello {{ undefined_variable }}", encoding="utf-8")

    engine = TemplateEngine(custom_template_dirs=[tmp_path])
    context = RenderContext(project_name="demo")
    with pytest.raises(TemplateError, match="Missing required template variable"):
        engine.render_template("bad.j2", context)


def test_custom_template_directory_override(tmp_path: Path) -> None:
    """Verify custom template directory overrides built-in blueprint."""
    custom_readme = tmp_path / "README.md.j2"
    custom_readme.write_text("CUSTOM README FOR {{ project_name }}", encoding="utf-8")

    engine = TemplateEngine(custom_template_dirs=[tmp_path])
    context = RenderContext(project_name="custom-project")

    rendered = engine.render_template("README.md.j2", context)
    assert rendered == "CUSTOM README FOR custom-project"

    # Built-in fallback for other templates
    agents_rendered = engine.render_template("AGENTS.md.j2", context)
    assert "AI Coding Agent Guidelines: custom-project" in agents_rendered


def test_spec_template_blueprint_target_and_sections() -> None:
    """Verify SPEC.md.j2 targets specs/spec-template.md and renders v2.0 sections."""
    engine = TemplateEngine()
    spec_def = next(b for b in engine.list_blueprints() if b.name == "SPEC.md.j2")
    assert spec_def.target_relative_path == Path("specs/spec-template.md")

    rendered = engine.render_template("SPEC.md.j2", RenderContext(project_name="demo-service"))
    assert "id: SPEC-0001" in rendered
    assert "## 1. Objective" in rendered
    assert "## 11. Execution guardrails (for agents and humans)" in rendered
    assert "Spec template v2.0 (demo-service)" in rendered
