# Interface Contract: Initialization Engine

**Component**: `ai_dev_toolkit.init`  
**Specification**: SPEC-006  
**Version**: `1.0.0`  

---

## 1. Trait Detector API (`ai_dev_toolkit.init.detector`)

```python
from pathlib import Path
from ai_dev_toolkit.init.models import DiscoveredTrait

class TraitDetector:
    """Discovers project technology traits by inspecting file markers."""

    def detect_traits(self, target_dir: Path) -> list[DiscoveredTrait]:
        """
        Inspects files in target_dir for ecosystem marker files.
        Returns list of DiscoveredTrait matching standard profiles.
        """
        ...
```

---

## 2. Init Orchestrator API (`ai_dev_toolkit.init.orchestrator`)

```python
from pathlib import Path
from ai_dev_toolkit.init.models import InitOptions, InitializationReport

class InitError(Exception):
    """Base exception for initialization errors."""

class InitOrchestrator:
    """Executes the 11-step project initialization lifecycle."""

    def initialize(self, options: InitOptions) -> InitializationReport:
        """
        Executes initialization lifecycle:
        1. Validates target directory.
        2. Detects traits if profiles not explicitly specified.
        3. Composes profiles and canonical rules.
        4. Renders blueprints via TemplateEngine.
        5. Generates agent instructions via AdapterRegistry.
        6. Plans non-destructive file operations.
        7. Writes artifacts (or simulates in dry_run).
        8. Writes .ai/config.yaml and .ai/sync-manifest.json.
        9. Returns complete InitializationReport.

        Raises:
            InitError: On permission errors or invalid profile/agent combinations.
        """
        ...
```

