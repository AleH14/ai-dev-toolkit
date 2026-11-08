"""Unit tests for in-memory secret sanitization."""

from __future__ import annotations

from ai_dev_toolkit.detect.sanitizer import sanitize_diagnostic_text


def test_sanitize_empty_string() -> None:
    """Verify empty string handling."""
    assert sanitize_diagnostic_text("") == ""


def test_sanitize_clean_string() -> None:
    """Verify text without secrets is unmodified."""
    clean = "git version 2.39.2 (Linux x86_64)"
    assert sanitize_diagnostic_text(clean) == clean


def test_sanitize_github_token() -> None:
    """Verify GitHub personal access tokens are masked."""
    raw = "Logged in to github.com as user (ghp_0123456789abcdefghijklmnopqrstuvwxyz)"
    sanitized = sanitize_diagnostic_text(raw)
    assert "ghp_" not in sanitized
    assert "[REDACTED_GH_TOKEN]" in sanitized


def test_sanitize_aws_access_key() -> None:
    """Verify AWS access key IDs are masked."""
    raw = "Configured AWS Access Key ID: AKIAIOSFODNN7EXAMPLE"
    sanitized = sanitize_diagnostic_text(raw)
    assert "AKIAIOSFODNN7EXAMPLE" not in sanitized
    assert "[REDACTED_AWS_KEY]" in sanitized


def test_sanitize_jwt() -> None:
    """Verify JWT bearer tokens are masked."""
    jwt = (
        "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
        "eyJzdWIiOiIxMjM0NTY3ODkwIn0.doNotLeakThisSignature12345"
    )
    sanitized = sanitize_diagnostic_text(jwt)
    assert "eyJhbGciOi" not in sanitized
    assert "[REDACTED_JWT]" in sanitized


def test_sanitize_private_key() -> None:
    """Verify private key headers are masked."""
    raw = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA0...\n-----END RSA PRIVATE KEY-----"
    sanitized = sanitize_diagnostic_text(raw)
    assert "-----BEGIN RSA PRIVATE KEY-----" not in sanitized
    assert "[REDACTED_PRIVATE_KEY]" in sanitized


def test_sanitize_generic_secret() -> None:
    """Verify generic key-value secrets are masked."""
    raw = "api_key: super_secret_api_key_12345"
    sanitized = sanitize_diagnostic_text(raw)
    assert "super_secret_api_key_12345" not in sanitized
    assert "[REDACTED]" in sanitized
