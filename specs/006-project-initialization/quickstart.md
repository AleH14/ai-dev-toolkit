# Quickstart Validation Guide: Project Initialization Workflow (SPEC-006)

**Feature**: Project Initialization Workflow (SPEC-006)  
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

### Scenario 2.1: Automated Initialization in Temporary Directory
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    orchestrator = InitOrchestrator()
    options = InitOptions(
        target_dir=target,
        project_name='test-project',
        profiles=['python', 'docker'],
        agents=['copilot', 'claude'],
    )
    report = orchestrator.initialize(options)
    print('Created files:', report.created_count)
    assert report.created_count >= 4
    assert (target / 'README.md').exists()
    assert (target / 'AGENTS.md').exists()
    assert (target / '.ai' / 'sync-manifest.json').exists()
    assert (target / '.ai' / 'config.yaml').exists()
    print('Init execution OK')
"
```

### Scenario 2.2: Dry-Run Mode (Zero Disk Mutation)
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    orchestrator = InitOrchestrator()
    options = InitOptions(
        target_dir=target,
        project_name='dry-run-project',
        profiles=['node'],
        agents=['copilot'],
        dry_run=True,
    )
    report = orchestrator.initialize(options)
    assert report.dry_run is True
    assert report.created_count >= 3
    # Verify no files were created on disk
    assert not (target / 'README.md').exists()
    assert not (target / '.ai').exists()
    print('Dry-run verification OK')
"
```

### Scenario 2.3: Idempotent Re-Execution & Non-Destructive Protection
```bash
uv run python -c "
import tempfile
from pathlib import Path
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.init.models import InitOptions

with tempfile.TemporaryDirectory() as tmpdir:
    target = Path(tmpdir)
    orchestrator = InitOrchestrator()
    options = InitOptions(
        target_dir=target,
        project_name='idempotent-project',
        profiles=['python'],
        agents=['copilot'],
    )
    r1 = orchestrator.initialize(options)
    assert r1.created_count >= 3

    # Run again without force - should skip all
    r2 = orchestrator.initialize(options)
    print('Run 2 created:', r2.created_count, 'skipped:', r2.skipped_count)
    assert r2.created_count == 0
    assert r2.skipped_count >= 3
    print('Idempotency verification OK')
"
```

---

## 3. CLI Validation Scenarios

### Scenario 3.1: Dry-Run Table Output
```bash
uv run ai init --dry-run --profile python --agent copilot
```
*Expected*: Displays formatted table of planned file operations with action `[created]` without creating any files.

### Scenario 3.2: Machine-Readable JSON Output
```bash
uv run ai init --dry-run --profile python --agent copilot --json
```
*Expected*: Outputs valid JSON conforming to the `InitializationReport` schema.

---

## 4. Test Suite Execution

Run the complete initialization test suite:
```bash
uv run pytest tests/test_init.py
```
*Expected*: 100% of initialization tests pass hermetically.

