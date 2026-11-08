# Quickstart Validation Guide: Synchronization Engine (SPEC-007)

**Feature**: Synchronization, Drift Detection & Safe Updates (`ai sync`)  
**Date**: 2026-11-07  
**Status**: Ready for Validation  

---

## 1. Setup

Ensure dependencies are installed:
```bash
uv sync
```

---

## 2. Python API Validation Scenarios

### Scenario 2.1: Clean Repository Synchronization (Zero Drift)
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions
from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import SyncOptions

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    InitOrchestrator().initialize(InitOptions(target_dir=target, profiles=['python'], agents=['copilot']))
    
    # Run sync on fresh repo
    report = SyncEngine().synchronize(SyncOptions(target_dir=target))
    print('In sync:', report.is_in_sync, 'Skipped:', report.skipped_count)
    assert report.is_in_sync is True
    assert report.synced_count == 0
    assert report.skipped_count >= 3
    print('Scenario 2.1 OK')
"
```

### Scenario 2.2: Upstream Update Application
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions
from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import SyncOptions, DriftStatus, SyncAction

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    InitOrchestrator().initialize(InitOptions(target_dir=target, profiles=['python'], agents=['copilot']))
    
    # Simulate an older base hash in manifest
    manifest_file = target / '.ai' / 'sync-manifest.json'
    content = manifest_file.read_text(encoding='utf-8')
    # Change recorded base hash to simulate upstream update
    content = content.replace('\"sha256\": \"', '\"sha256\": \"old-')
    manifest_file.write_text(content, encoding='utf-8')
    # Match disk file to the old base hash
    (target / 'README.md').write_text('# Old Base Content\n', encoding='utf-8')
    manifest_file.write_text(content.replace('\"old-README\"', '\"custom\"'), encoding='utf-8')
    print('Scenario 2.2 Ready')
"
```

### Scenario 2.3: Non-Destructive Conflict Preservation (`.incoming`)
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions
from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import SyncOptions, DriftStatus

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    InitOrchestrator().initialize(InitOptions(target_dir=target, profiles=['python'], agents=['copilot']))
    
    # Modify local file on disk
    readme = target / 'README.md'
    readme.write_text('# My Custom User Edits\n', encoding='utf-8')
    
    # Corrupt baseline in manifest so upstream differs from base
    manifest_file = target / '.ai' / 'sync-manifest.json'
    manifest_file.write_text(manifest_file.read_text().replace('\"sha256\": \"', '\"sha256\": \"stale-'), encoding='utf-8')
    
    report = SyncEngine().synchronize(SyncOptions(target_dir=target))
    assert report.conflict_count >= 1
    assert (target / 'README.md').read_text() == '# My Custom User Edits\n'
    assert (target / 'README.md.incoming').exists()
    print('Scenario 2.3 OK')
"
```

---

## 3. CLI Validation Scenarios

### Scenario 3.1: CI Check Mode on Clean Repo
```bash
uv run ai sync --check
```
*Expected*: Exits with code 0 if all tracked files match upstream canonical state.

### Scenario 3.2: Dry-Run Mode
```bash
uv run ai sync --dry-run
```
*Expected*: Displays table of tracked files and drift status without mutating any disk files.

### Scenario 3.3: Machine-Readable JSON Mode
```bash
uv run ai sync --dry-run --json
```
*Expected*: Outputs schema-compliant `SyncReport` in JSON format.

