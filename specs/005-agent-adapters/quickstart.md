# Quickstart Validation Guide: AI Agent Integration Adapters (SPEC-005)

**Feature**: AI Agent Integration Adapters (SPEC-005)  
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

### Scenario 2.1: Core Assistant Adapter Generation
```bash
uv run python -c "
from pathlib import Path
from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.adapters.models import AdapterContext
from ai_dev_toolkit.rules.definitions import CANONICAL_RULES

registry = AdapterRegistry()
context = AdapterContext(
    project_name='demo-app',
    profiles=['python', 'docker'],
    tools=['python', 'uv', 'docker'],
    rules=CANONICAL_RULES[:4],
)

for agent_id in ['copilot', 'claude', 'codex']:
    adapter = registry.get_adapter(agent_id)
    artifacts = adapter.generate(context)
    assert len(artifacts) >= 1
    artifact = artifacts[0]
    print(f'{agent_id} generated {artifact.target_path} ({len(artifact.content)} bytes, hash: {artifact.content_hash[:8]}...)')
    assert 'demo-app' in artifact.content
    assert '{{' not in artifact.content
print('Core assistants OK')
"
```

### Scenario 2.2: Autonomous Agent Adapter Generation (Antigravity & Devin)
```bash
uv run python -c "
from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.adapters.models import AdapterContext
from ai_dev_toolkit.rules.definitions import CANONICAL_RULES

registry = AdapterRegistry()
context = AdapterContext(
    project_name='autonomous-service',
    profiles=['python', 'cloud'],
    tools=['python', 'uv', 'docker', 'git'],
    rules=CANONICAL_RULES,
)

# Antigravity adapter
ag_adapter = registry.get_adapter('antigravity')
ag_artifacts = ag_adapter.generate(context)
assert len(ag_artifacts) >= 2
print(f'Antigravity generated {len(ag_artifacts)} artifacts:')
for a in ag_artifacts:
    print(f' - {a.target_path}')

# Devin adapter
devin_adapter = registry.get_adapter('devin')
devin_artifacts = devin_adapter.generate(context)
assert len(devin_artifacts) == 1
print(f'Devin generated: {devin_artifacts[0].target_path}')
print('Autonomous agents OK')
"
```

### Scenario 2.3: Registry Path Collision Detection
```bash
uv run python -c "
from ai_dev_toolkit.adapters.registry import AdapterRegistry

registry = AdapterRegistry()
conflicts = registry.detect_path_conflicts(['copilot', 'claude', 'codex', 'antigravity', 'devin'])
print('Detected path conflicts:', conflicts)
assert len(conflicts) == 0
print('Registry conflict check OK')
"
```

---

## 3. CLI Validation Scenario

Inspect all 5 supported agent adapters:
```bash
uv run ai list agents
uv run ai list agents --json
```
*Expected*: Formatted table and JSON array listing `copilot`, `claude`, `codex`, `antigravity`, and `devin`.

---

## 4. Test Suite Execution

Run the complete adapters test suite:
```bash
uv run pytest tests/test_adapters.py
```
*Expected*: 100% of adapter tests pass hermetically.

