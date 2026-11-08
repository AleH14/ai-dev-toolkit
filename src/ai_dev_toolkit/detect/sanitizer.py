"""In-memory secret sanitizer for diagnostic outputs and logs."""

from __future__ import annotations

import re

# Pre-compiled regex patterns for sensitive tokens and credentials
_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    # GitHub personal access tokens
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{36,}\b"), "[REDACTED_GH_TOKEN]"),
    # AWS Access Key IDs
    (re.compile(r"\b(?:AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    # JSON Web Tokens (JWT)
    (
        re.compile(r"\bey[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.[A-Za-z0-9-_.+/=]*\b"),
        "[REDACTED_JWT]",
    ),
    # Private Key blocks
    (
        re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----[\s\S]*?-----END [A-Z ]+PRIVATE KEY-----"),
        "[REDACTED_PRIVATE_KEY]",
    ),
    (re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    # Generic password / secret / token key-value pairs
    (
        re.compile(
            r"(?i)\b(password|token|secret|api[_-]?key|auth(?:entication)?)\s*[:=]\s*['\"]?([A-Za-z0-9_/-]{8,})['\"]?"
        ),
        r"\1: [REDACTED]",
    ),
]


def sanitize_diagnostic_text(text: str) -> str:
    """Masks authorization tokens, API keys, and private credentials.

    Args:
        text: Raw terminal or log output.

    Returns:
        Sanitized string safe for logging or display.
    """
    if not text:
        return ""

    sanitized = text
    for pattern, replacement in _PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)

    return sanitized
