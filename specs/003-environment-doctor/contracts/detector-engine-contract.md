# Interface Contract: Detector Engine & Prober

**Component**: `ai_dev_toolkit.detect`  
**Specification**: SPEC-003  
**Version**: `1.0.0`  

---

## 1. Detector Engine API

```python
from pathlib import Path
from ai_dev_toolkit.detect.models import (
    EnvironmentReport,
    ToolDefinition,
    ToolDetectionResult,
)

class DetectEngine:
    """Core discovery engine coordinating tool probing and sanitization."""

    def __init__(self, tools: list[ToolDefinition] | None = None) -> None:
        """Initializes engine with registered tool definitions (defaults to 10 core tools)."""
        ...

    def get_registered_tool_ids(self) -> list[str]:
        """Returns list of valid registered tool identifiers."""
        ...

    def probe_tool(self, tool_id: str, timeout_sec: float = 5.0) -> ToolDetectionResult:
        """Executes non-invasive inspection of a single tool.

        Raises KeyError if tool_id is not registered.
        """
        ...

    def diagnose_environment(
        self,
        specific_tool: str | None = None,
        timeout_sec: float = 5.0,
    ) -> EnvironmentReport:
        """Probes all registered tools (or single specific tool) and computes health score."""
        ...
```

---

## 2. In-Memory Sanitizer API

```python
def sanitize_diagnostic_text(text: str) -> str:
    """Masks authorization tokens, API keys, and private credentials using regex filters.

    Returns:
        Sanitized string safe for logging or terminal display.
    """
    ...
```

