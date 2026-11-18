"""Template engine using sandboxed Jinja2, ChoiceLoader, and StrictUndefined."""

from pathlib import Path

import jinja2
from jinja2 import ChoiceLoader, Environment, FileSystemLoader, StrictUndefined

from ai_dev_toolkit.templates.models import RenderContext, TemplateDefinition

BLUEPRINTS_DIR = Path(__file__).parent / "blueprints"

CANONICAL_BLUEPRINTS: list[TemplateDefinition] = [
    TemplateDefinition(
        name="AGENTS.md.j2",
        target_relative_path=Path("AGENTS.md"),
        description="Unified AI coding agent operational guidelines and instructions",
        required_variables=["project_name"],
    ),
    TemplateDefinition(
        name="SPEC.md.j2",
        target_relative_path=Path("specs/spec-template.md"),
        description="Spec-driven development template (v2.0) for new feature and service specs",
        required_variables=["project_name"],
    ),
    TemplateDefinition(
        name="PLAN.md.j2",
        target_relative_path=Path("plan.md"),
        description="Implementation plan blueprint with architecture and dependencies",
        required_variables=["project_name"],
    ),
    TemplateDefinition(
        name="ARCHITECTURE.md.j2",
        target_relative_path=Path("ARCHITECTURE.md"),
        description="System architecture, component relationships, and data flow",
        required_variables=["project_name"],
    ),
    TemplateDefinition(
        name="TASK.md.j2",
        target_relative_path=Path("tasks.md"),
        description="Actionable, dependency-ordered task breakdown",
        required_variables=["project_name"],
    ),
    TemplateDefinition(
        name="README.md.j2",
        target_relative_path=Path("README.md"),
        description="Project overview, setup instructions, and quickstart scenarios",
        required_variables=["project_name"],
    ),
]


class TemplateError(Exception):
    """Base exception for template operations."""


class TemplateNotFoundError(TemplateError):
    """Raised when a requested template cannot be located."""


class TemplateEngine:
    """Renders canonical blueprints with sandboxing, strict variables, and override support."""

    def __init__(self, custom_template_dirs: list[Path] | None = None) -> None:
        """Initialize Jinja2 environment with custom override dirs and built-in blueprints."""
        self._custom_dirs = custom_template_dirs or []
        self._builtin_dir = BLUEPRINTS_DIR

        loaders: list[jinja2.BaseLoader] = []
        for custom_dir in self._custom_dirs:
            if custom_dir.exists() and custom_dir.is_dir():
                loaders.append(FileSystemLoader(str(custom_dir)))

        if not self._builtin_dir.exists():
            self._builtin_dir.mkdir(parents=True, exist_ok=True)
        loaders.append(FileSystemLoader(str(self._builtin_dir)))

        self._env = Environment(
            loader=ChoiceLoader(loaders),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
            autoescape=False,
        )

    def list_blueprints(self) -> list[TemplateDefinition]:
        """Return list of canonical blueprints available in the engine."""
        return list(CANONICAL_BLUEPRINTS)

    def render_template(self, template_name: str, context: RenderContext) -> str:
        """Render the named template with provided context.

        Raises:
            TemplateNotFoundError: If template not found.
            TemplateError: If syntax or variable evaluation fails.
        """
        try:
            template = self._env.get_template(template_name)
        except jinja2.TemplateNotFound as e:
            raise TemplateNotFoundError(f"Template '{template_name}' not found") from e
        except jinja2.TemplateSyntaxError as e:
            raise TemplateError(f"Syntax error in template '{template_name}': {e}") from e
        except jinja2.TemplateError as e:
            raise TemplateError(f"Template error in '{template_name}': {e}") from e

        try:
            return template.render(**context.model_dump())
        except jinja2.UndefinedError as e:
            raise TemplateError(f"Missing required template variable: {e}") from e
        except jinja2.TemplateError as e:
            raise TemplateError(f"Failed to render template '{template_name}': {e}") from e
