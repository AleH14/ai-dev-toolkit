"""AI coding agent integration adapters."""

from ai_dev_toolkit.adapters.base import BaseAgentAdapter
from ai_dev_toolkit.adapters.definitions import STANDARD_AGENTS
from ai_dev_toolkit.adapters.models import (
    AdapterContext,
    AgentDefinition,
    AgentOutputArtifact,
)
from ai_dev_toolkit.adapters.registry import (
    AdapterError,
    AdapterNotFoundError,
    AdapterPathConflictError,
    AdapterRegistry,
)

__all__ = [
    "AdapterContext",
    "AdapterError",
    "AdapterNotFoundError",
    "AdapterPathConflictError",
    "AdapterRegistry",
    "AgentDefinition",
    "AgentOutputArtifact",
    "BaseAgentAdapter",
    "STANDARD_AGENTS",
]
