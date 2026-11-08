"""Configuration error types."""

from __future__ import annotations


class ConfigError(Exception):
    """Base exception for all configuration operations."""


class ConfigValidationError(ConfigError):
    """Raised when configuration fails schema validation or YAML parsing."""

    def __init__(self, message: str, details: list[str] | None = None) -> None:
        super().__init__(message)
        self.details = details or []

    def __str__(self) -> str:
        base = super().__str__()
        if not self.details:
            return base
        formatted_details = "\n  - ".join(self.details)
        return f"{base}\n  - {formatted_details}"

