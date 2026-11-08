# Quickstart Validation Guide: Environment Discovery & Doctor Subsystem (SPEC-003)

**Feature**: Environment Discovery & Doctor Subsystem (SPEC-003)  
**Date**: 2026-11-07  
**Status**: Ready for Validation  

---

## 1. Setup

Ensure the virtual environment is updated:
```bash
uv sync
```

---

## 2. CLI Validation Scenarios

### Scenario 2.1: Full Environment Inspection
```bash
uv run ai doctor
```
*Expected*: Renders formatted table containing all 10 developer tools (Git, gh, Docker, Docker Compose, Python, Node, npm, uv, AWS CLI, Terraform) with colored status pills and overall health score.

### Scenario 2.2: Single Tool Inspection
```bash
uv run ai doctor uv
```
*Expected*: Probes and displays status specifically for `uv`.

### Scenario 2.3: Machine-Readable JSON Output
```bash
uv run ai doctor --json
```
*Expected*: Emits valid JSON payload matching the `EnvironmentReport` schema:
```json
{
  "system": { "os": "Linux", ... },
  "health_score": "healthy",
  "tools": [...]
}
```

### Scenario 2.4: Strict Mode Handling
```bash
uv run ai doctor --strict
```
*Expected*: If any tool is missing or unverified, exits with code `3` and prints remediation commands. If all tools are healthy, exits with code `0`.

### Scenario 2.5: Unrecognized Tool Error
```bash
uv run ai doctor non-existent-tool
```
*Expected*: Fails with exit code `2` (Usage Error) and displays a list of valid tool options.

---

## 3. Secret Redaction Verification

```bash
uv run python -c "
from ai_dev_toolkit.detect.sanitizer import sanitize_diagnostic_text
raw = 'Token: ghp_123456789012345678901234567890123456 and AWS AKIAIOSFODNN7EXAMPLE'
sanitized = sanitize_diagnostic_text(raw)
print('Sanitized:', sanitized)
assert 'ghp_' not in sanitized
assert 'AKIA' not in sanitized
print('Redaction test passed!')
"
```
*Expected*: Output confirms credentials have been replaced with `[REDACTED_GH_TOKEN]` and `[REDACTED_AWS_KEY]`.

---

## 4. Test Suite Execution

Run all detector unit tests:
```bash
uv run pytest tests/test_doctor.py
```
*Expected*: 100% of unit tests pass.

