# Interface Contract: Tool Detector Subsystem

**Component**: `ai_dev_toolkit.detect`  
**Standard**: Environment Diagnostic Protocol  
**Version**: `1.0.0`  

---

## 1. Detector Interface

Every discoverable tool registers a `ToolDetector` conforming to the detection contract:

```python
from abc import ABC, abstractmethod
from ai_dev_toolkit.detect.models import ToolDefinition, ToolDetectionResult

class BaseToolDetector(ABC):
    @property
    @abstractmethod
    def definition(self) -> ToolDefinition:
        """Metadata, executable candidates, and probe commands."""
        ...

    @abstractmethod
    def probe(self, timeout_sec: float = 5.0) -> ToolDetectionResult:
        """Execute non-invasive inspection of the tool on the host OS."""
        ...
```

---

## 2. Standard Probing Sequence

1. **Path Resolution**: `shutil.which(candidate)` is queried across each item in `executable_candidates`. If none resolve, return `ToolStatus.NOT_INSTALLED`.
2. **Execution & Version Check**:
   - Execute `[resolved_path, *version_args]` via `subprocess.run(shell=False, timeout=timeout_sec, capture_output=True)`.
   - If return code != 0 or execution times out: return `ToolStatus.INSTALLED` or `INCONCLUSIVE`.
   - If regex match succeeds on stdout/stderr: extract `detected_version`, transition status to `ToolStatus.ACCESSIBLE`.
3. **Authentication Check** (Optional):
   - If `auth_command` is defined: run check command.
   - If exit code == 0: set `authenticated = True`, status = `ToolStatus.AUTHENTICATED`.
   - Else: set `authenticated = False`.
4. **Operational Check** (Optional):
   - If `verification_command` is defined: execute dry-run check.
   - If exit code == 0: transition status to `ToolStatus.OPERATIONAL`.

