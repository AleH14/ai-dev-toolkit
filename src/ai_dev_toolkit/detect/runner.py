"""Subprocess command runner with timeout and cross-platform executable resolution."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ai_dev_toolkit.detect.sanitizer import sanitize_diagnostic_text


def resolve_executable(executable_candidates: list[str]) -> Path | None:
    """Finds the first available executable candidate on system PATH."""
    for candidate in executable_candidates:
        resolved = shutil.which(candidate)
        if resolved:
            return Path(resolved)
    return None


def execute_probe(
    executable_path: Path,
    args: list[str],
    timeout_sec: float = 5.0,
) -> tuple[int, str, str | None]:
    """Executes a command safely with shell=False and strict timeout.

    Returns:
        (returncode, sanitized_output, error_message)
    """
    try:
        proc = subprocess.run(
            [str(executable_path), *args],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            shell=False,
            check=False,
        )
        combined = (proc.stdout or "") + (proc.stderr or "")
        sanitized = sanitize_diagnostic_text(combined.strip())
        return proc.returncode, sanitized, None
    except subprocess.TimeoutExpired:
        return -1, "", f"Command timed out after {timeout_sec:.1f}s"
    except OSError as exc:
        return -1, "", f"Execution error: {exc}"
