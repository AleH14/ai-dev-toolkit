# Interface Contract: Template Engine

**Component**: `ai_dev_toolkit.templates`  
**Specification**: SPEC-004  
**Version**: `1.0.0`  

---

## 1. Template Engine API

```python
from pathlib import Path
from ai_dev_toolkit.templates.models import RenderContext, TemplateDefinition

class TemplateError(Exception):
    """Base exception for template operations."""

class TemplateNotFoundError(TemplateError):
    """Raised when a requested template cannot be located."""

class TemplateEngine:
    """Renders canonical blueprints with sandboxing, strict variables, and override support."""

    def __init__(self, custom_template_dirs: list[Path] | None = None) -> None:
        """Initializes Jinja2 environment with custom override dirs and built-in blueprints."""
        ...

    def list_blueprints(self) -> list[TemplateDefinition]:
        """Returns list of canonical blueprints available in the engine."""
        ...

    def render_template(self, template_name: str, context: RenderContext) -> str:
        """
        Renders the named template with the provided context dictionary.
        Raises TemplateNotFoundError if template not found.
        Raises TemplateError if syntax or variable evaluation fails.
        """
        ...
```

