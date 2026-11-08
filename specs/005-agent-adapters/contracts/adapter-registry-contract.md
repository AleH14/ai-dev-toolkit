# Interface Contract: Adapter Registry

**Component**: `ai_dev_toolkit.adapters.registry`  
**Specification**: SPEC-005  
**Version**: `1.0.0`  

---

## 1. Adapter Registry API

```python
from pathlib import Path
from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.models import AgentDefinition

class AdapterError(Exception):
    """Base exception for agent adapter operations."""

class AdapterNotFoundError(AdapterError):
    """Raised when an unknown agent adapter ID is requested."""

class AdapterPathConflictError(AdapterError):
    """Raised when multiple selected adapters target the same file path."""

class AdapterRegistry:
    """Manages discovery, registration, and instantiation of agent adapters."""

    def __init__(self, adapters: list[type[BaseAgentAdapter]] | None = None) -> None:
        """Initializes registry with default adapters (Copilot, Claude, Codex, Antigravity, Devin)."""
        ...

    def list_adapters(self) -> list[AgentDefinition]:
        """Returns metadata definitions for all registered adapters."""
        ...

    def get_adapter(self, agent_id: str) -> BaseAgentAdapter:
        """
        Retrieves an instantiated adapter by ID.
        Raises AdapterNotFoundError if agent_id is not registered.
        """
        ...

    def validate_agent_ids(self, agent_ids: list[str]) -> list[str]:
        """Returns list of unknown/unregistered agent IDs."""
        ...

    def detect_path_conflicts(self, agent_ids: list[str]) -> list[str]:
        """
        Checks if selected agents generate overlapping target file paths.
        Returns list of conflict descriptions or raises AdapterPathConflictError.
        """
        ...
```

