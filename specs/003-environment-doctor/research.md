# Phase 0 Research: Environment Discovery & Doctor Subsystem (SPEC-003)

**Feature**: Environment Discovery & Doctor Subsystem (SPEC-003)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. Cross-Platform Subprocess Probing & Timeout Architecture

### Decision
Implement a centralized execution helper `run_tool_command` in `ai_dev_toolkit.detect.runner`:
```python
import shutil
import subprocess

def run_tool_command(
    executable_candidates: list[str],
    args: list[str],
    timeout_sec: float = 5.0,
) -> tuple[Path | None, subprocess.CompletedProcess[str] | None, str | None]:
    """Finds first available executable and executes it safely with shell=False.

    Returns:
        (resolved_path, completed_process, error_message)
    """
    for candidate in executable_candidates:
        exe_path = shutil.which(candidate)
        if exe_path:
            break
    else:
        return None, None, "Executable not found on system PATH"

    try:
        proc = subprocess.run(
            [exe_path, *args],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            shell=False,
            check=False,
        )
        return Path(exe_path), proc, None
    except subprocess.TimeoutExpired:
        return Path(exe_path), None, f"Command timed out after {timeout_sec}s"
    except OSError as exc:
        return Path(exe_path), None, f"OS execution error: {exc}"
```

### Rationale
- `shutil.which` automatically accounts for Windows `.exe`, `.cmd`, and `.bat` extensions via `PATHEXT`.
- `shell=False` protects against command injection vulnerabilities and avoids spawning intermediate shell processes.
- Strict `timeout=5.0` guarantees `ai doctor` will never block indefinitely if a tool hangs on interactive input or network calls.

---

## 2. In-Memory Secret Redaction Architecture

### Decision
Implement `sanitize_diagnostic_text(text: str) -> str` in `ai_dev_toolkit.detect.sanitizer`.

Applied regex filters:
1. **GitHub Personal Access Tokens**: `\bgh[pousr]_[A-Za-z0-9_]{36,}\b` -> `[REDACTED_GH_TOKEN]`
2. **AWS Access Keys & Secrets**:
   - `\b(AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b` -> `[REDACTED_AWS_KEY]`
   - `\b[A-Za-z0-9/+=]{40}\b` (when matched near AWS keywords) -> `[REDACTED_AWS_SECRET]`
3. **Bearer Tokens / JWTs**: `\bey[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*\b` -> `[REDACTED_JWT]`
4. **Private Key Headers**: `-----BEGIN [A-Z ]+PRIVATE KEY-----` -> `[REDACTED_PRIVATE_KEY]`
5. **Generic Credentials**: `(?i)(password|token|secret|api_key|auth)\s*[:=]\s*['"]?([^\s'"]+)` -> `\1: [REDACTED]`

### Rationale
- Strictly adheres to Constitutional Principle 7 (Strict Security & Secret Hygiene).
- Ensures that environment diagnostics (`gh auth status`, `aws configure list`) can be safely shown in logs, terminal output, and issue tickets without leaking credentials.

---

## 3. Tool Probing Specifications (10 Core Tools)

| Tool ID | Display Name | Candidate Binaries | Version Probe | Version Regex | Auth / Operational Check |
|:---|:---|:---|:---|:---|:---|
| `git` | Git | `["git"]` | `["--version"]` | `git version (\d+\.\d+(?:\.\d+)?)` | N/A (operational if accessible) |
| `gh` | GitHub CLI | `["gh"]` | `["--version"]` | `gh version (\d+\.\d+(?:\.\d+)?)` | `["auth", "status"]` (rc=0 -> AUTHENTICATED) |
| `docker` | Docker | `["docker"]` | `["--version"]` | `Docker version (\d+\.\d+(?:\.\d+)?)` | `["info"]` (rc=0 -> OPERATIONAL daemon) |
| `docker-compose` | Docker Compose | `["docker", "docker-compose"]` | `["compose", "version"]` (fallback `["--version"]`) | `(?:Docker Compose version v?|version )(\d+\.\d+(?:\.\d+)?)` | Operational if version passes |
| `python` | Python | `["python3", "python"]` | `["--version"]` | `Python (\d+\.\d+(?:\.\d+)?)` | Operational if accessible |
| `node` | Node.js | `["node"]` | `["--version"]` | `v?(\d+\.\d+(?:\.\d+)?)` | Operational if accessible |
| `npm` | npm | `["npm"]` | `["--version"]` | `(\d+\.\d+(?:\.\d+)?)` | Operational if accessible |
| `uv` | Astral uv | `["uv"]` | `["--version"]` | `uv (\d+\.\d+(?:\.\d+)?)` | Operational if accessible |
| `aws` | AWS CLI | `["aws"]` | `["--version"]` | `aws-cli/(\d+\.\d+(?:\.\d+)?)` | `["sts", "get-caller-identity"]` (optional) |
| `terraform` | Terraform | `["terraform"]` | `["version"]` | `Terraform v?(\d+\.\d+(?:\.\d+)?)` | Operational if accessible |

---

## 4. Status Determination Logic

```mermaid
flowchart TD
    Start["Probe Tool"] --> CheckPath{"Found on PATH?"}
    CheckPath -- No --> NotInstalled["NOT_INSTALLED"]
    CheckPath -- Yes --> RunVersion["Run Version Probe (<= 5s)"]
    RunVersion --> VerSuccess{"RC == 0 & Regex Match?"}
    VerSuccess -- No --> Inconclusive["INCONCLUSIVE or INSTALLED"]
    VerSuccess -- Yes --> HasAuth{"Auth Check Defined?"}
    HasAuth -- Yes --> RunAuth["Run Auth Command"]
    RunAuth --> AuthSuccess{"Auth RC == 0?"}
    AuthSuccess -- Yes --> Authenticated["AUTHENTICATED"]
    AuthSuccess -- No --> Accessible["ACCESSIBLE (Auth Pending)"]
    HasAuth -- No --> HasOp{"Operational Check Defined?"}
    HasOp -- Yes --> RunOp["Run Operational Check"]
    RunOp --> OpSuccess{"Op RC == 0?"}
    OpSuccess -- Yes --> Operational["OPERATIONAL"]
    OpSuccess -- No --> Accessible
    HasOp -- No --> Operational
    Authenticated --> RunOpCheck{"Operational Check Defined?"}
    RunOpCheck -- Yes --> RunOp2["Run Operational Check"]
    RunOp2 -- Yes --> Operational
    RunOpCheck -- No --> Authenticated
```

