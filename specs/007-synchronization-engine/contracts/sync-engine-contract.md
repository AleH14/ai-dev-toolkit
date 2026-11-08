# Interface Contract: Synchronization Engine

**Component**: `ai_dev_toolkit.sync.engine`  
**Specification**: SPEC-007  
**Version**: `1.0.0`  

---

## 1. SyncEngine API

```python
from pathlib import Path
from ai_dev_toolkit.sync.models import SyncOptions, SyncReport, SyncError

class SyncEngine:
    """Executes 3-way project synchronization and drift detection."""

    def __init__(
        self,
        profile_registry: ProfileRegistry | None = None,
        rules_registry: RulesRegistry | None = None,
        template_engine: TemplateEngine | None = None,
        adapter_registry: AdapterRegistry | None = None,
    ) -> None:
        """Initialize sync engine dependencies."""
        ...

    def synchronize(self, options: SyncOptions) -> SyncReport:
        """
        Execute 3-way synchronization for target repository:
        1. Validates target repository has .ai/config.yaml and .ai/sync-manifest.json.
        2. Loads active profiles, active agents, and baseline file digests.
        3. Renders upstream templates and agent instructions in-memory.
        4. Calculates disk SHA-256 digests for all tracked files.
        5. Computes 3-way comparison (Base vs Local vs Upstream).
        6. Applies non-destructive file updates or generates .incoming / .bak copies.
        7. Updates .ai/sync-manifest.json with new digests and last_synced_at timestamp.
        8. Returns structured SyncReport.

        Raises:
            SyncError: If target directory is uninitialized (exit_code=2) or permission error (exit_code=1).
        """
        ...
```

