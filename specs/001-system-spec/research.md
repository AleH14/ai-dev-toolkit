# Phase 0 Research: Master System Specification (SPEC-001)

**Feature**: Master System Specification (SPEC-001)  
**Date**: 2026-11-07  
**Status**: Resolved  

---

## 1. Project Packaging & Directory Layout

### Decision
Adopt the standard Python `src/` layout managed by Astral's `uv`:
```text
src/
└── ai_dev_toolkit/
    ├── __init__.py
    ├── cli/
    ├── core/
    ├── config/
    ├── detect/
    ├── rules/
    ├── templates/
    ├── skills/
    ├── profiles/
    ├── adapters/
    ├── init/
    ├── sync/
    └── report/
tests/
├── unit/
├── integration/
└── contract/
```

### Rationale
- `src/` layout prevents accidental imports of uninstalled local files during testing, guaranteeing that tests execute against the exact package installed in the environment.
- `uv` provides sub-second dependency resolution, lockfile determinism (`uv.lock`), and virtual environment management compliant with PEP 517/518 and PEP 621.
- Clear modular subpackages map 1:1 to the 7 architectural subsystem boundaries ratified in the Constitution.

### Alternatives Considered
- Flat repository layout (`ai_dev_toolkit/` in repo root): Rejected because pytest can import local code instead of the installed wheel, masking packaging and entrypoint errors.
- Monorepo with independent packages: Rejected as premature overengineering for MVP; a single modular package with internal decoupling is simpler and satisfies all constitutional constraints.

---

## 2. Cross-Platform Process Execution & Tool Discovery

### Decision
Use standard library `shutil.which` for executable resolution, coupled with `subprocess.run(shell=False)` with mandatory timeouts (5.0s per probe) and cross-platform error catching.

```python
# Conceptual probe pattern
import shutil
import subprocess

def probe_tool(command: list[str], timeout_sec: float = 5.0) -> subprocess.CompletedProcess[str]:
    exe = shutil.which(command[0])
    if not exe:
        raise FileNotFoundError(f"{command[0]} not found on PATH")
    return subprocess.run(
        [exe, *command[1:]],
        capture_output=True,
        text=True,
        timeout=timeout_sec,
        shell=False,
        check=False,
    )
```

### Rationale
- Windows executable resolution differs from POSIX (e.g., `git.exe`, `npm.cmd`, `uv.exe`). `shutil.which` queries `PATHEXT` on Windows automatically.
- `shell=False` avoids shell injection vulnerabilities and eliminates shell differences (`cmd.exe`, `powershell`, `/bin/sh`, `/bin/bash`).
- Enforcing `timeout=5.0` ensures `ai doctor` will never block indefinitely if a tool hangs on interactive input or network calls.

### Alternatives Considered
- Invoking via system shell (`shell=True`): Rejected due to security risks and shell syntax incompatibility across Windows and POSIX.
- Direct API bindings for each tool: Rejected because tools like Terraform, Docker, and AWS CLI are external binaries, and binary presence detection via CLI is the universal standard.

---

## 3. Secret Redaction Architecture

### Decision
Implement an in-memory streaming regex redaction filter applied to all raw command outputs, stdout, stderr, and debug logs before display or serialization.

Standard pattern categories redacted:
- Bearer tokens and JWTs (`ey[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*`)
- GitHub tokens (`gh[pousr]_[A-Za-z0-9_]{36,}`)
- AWS Access Key IDs and Secrets (`AKIA[0-9A-Z]{16}`, `[0-9a-zA-Z/+]{40}`)
- Private Key headers (`-----BEGIN [A-Z ]+PRIVATE KEY-----`)
- Generic key-value pairs matching `(?i)(password|token|secret|api_key|auth)\s*[:=]\s*['"]?([^\s'"]+)`

### Rationale
- Developers will run `ai doctor` in environments where `gh auth status` or `aws sts get-caller-identity` might output sensitive account tokens.
- Strict compliance with Constitutional Principle 7 (Strict Security & Secret Hygiene).

### Alternatives Considered
- Relying on external third-party secret scanners: Rejected for core runtime to avoid heavyweight dependencies; lightweight, compiled standard-library `re` patterns provide instant, zero-dependency protection.

---

## 4. 3-Way Merge & Non-Destructive File Synchronization

### Decision
Store baseline cryptographic hashes (SHA-256) in `<project_root>/.ai/sync-manifest.json` for every managed file.

During `ai sync`:
1. Compute `hash_current = sha256(local_file)`
2. Retrieve `hash_baseline = manifest[file].sha256`
3. Retrieve `hash_upstream = sha256(new_template_render)`

State matrix:
- `hash_current == hash_baseline` and `hash_baseline == hash_upstream`: File unchanged, no-op.
- `hash_current == hash_baseline` and `hash_baseline != hash_upstream`: Local file unmodified by user; safe auto-update.
- `hash_current != hash_baseline` and `hash_baseline == hash_upstream`: User customized local file; upstream template unchanged; retain user version.
- `hash_current != hash_baseline` and `hash_baseline != hash_upstream`: **Conflict**. Both user and upstream modified file. Prompt user (`[K]eep`, `[O]verwrite with backup`, `[S]ide-by-side .new`).

### Rationale
- Completely eliminates silent overwriting (Constitutional Principle 5).
- Deterministic, verifiable, and works offline without requiring git history or complex VCS hooks.

### Alternatives Considered
- Direct Git diff/merge drivers: Rejected because projects might not be initialized as git repositories or may have untracked files.
- Timestamp-based checks: Rejected because file mtimes are unreliable across checkouts, clones, and OS file copies.

---

## 5. Agent Adapter Interface Architecture

### Decision
Define a formal typed `AgentAdapter` abstract base class (using `abc.ABC` and Pydantic context objects) in `ai_dev_toolkit.adapters.base`:

```python
from abc import ABC, abstractmethod
from pathlib import Path
from pydantic import BaseModel

class AdapterRenderContext(BaseModel):
    project_name: str
    project_root: Path
    rules: list[dict]
    profiles: list[str]
    tools: list[str]

class GeneratedFile(BaseModel):
    relative_path: Path
    content: str
    is_executable: bool = False

class AgentAdapter(ABC):
    @property
    @abstractmethod
    def agent_id(self) -> str: ...

    @property
    @abstractmethod
    def display_name(self) -> str: ...

    @abstractmethod
    def generate_configurations(self, context: AdapterRenderContext) -> list[GeneratedFile]: ...
```

### Rationale
- Strongly decoupled: Adapters have no knowledge of each other or the CLI.
- Extensible: Implementing a new agent (e.g., Antigravity, Cursor) requires writing one self-contained class that returns `list[GeneratedFile]`.
- Enforces typing and schema validation using Pydantic.

### Alternatives Considered
- Duck typing / loosely typed dictionaries: Rejected due to risk of silent attribute missing errors across third-party adapters.
- Dynamic plugin system via entry points in Phase 1: Deferred to Phase 2 to keep Phase 1 simple and robust (Constitutional Principle 2 & Development Constraints).

