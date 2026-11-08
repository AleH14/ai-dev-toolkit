# Quickstart Validation Guide: Canonical Rules, Profiles & Template Engine (SPEC-004)

**Feature**: Canonical Rules, Profiles & Template Engine (SPEC-004)  
**Date**: 2026-11-07  
**Status**: Ready for Validation  

---

## 1. Setup

Verify package dependencies:
```bash
uv sync
```

---

## 2. CLI Validation Scenarios

### Scenario 2.1: Listing Profiles
```bash
uv run ai list profiles
```
*Expected*: Renders formatted table of all 5 technology profiles (Python, Node.js, Docker, Cloud, Machine Learning) showing display names, descriptions, and required tools.

```bash
uv run ai list profiles --json
```
*Expected*: Emits a JSON array of profile definitions conforming to `TechnologyProfile`.

### Scenario 2.2: Listing Canonical Rules
```bash
uv run ai list rules
```
*Expected*: Renders table of canonical rules across the 8 domains.

```bash
uv run ai list rules --domain git
```
*Expected*: Renders only rules in the `git` domain (e.g. `git/conventional-commits`).

### Scenario 2.3: Listing Skills and Agents
```bash
uv run ai list skills
uv run ai list agents
```
*Expected*: Displays procedural skills (`sdd-workflow`, etc.) and supported agents (Codex, Copilot, Claude Code).

---

## 3. Python API Validation Scenarios

### Scenario 3.1: Profile Composition & Cycle Detection
```bash
uv run python -c "
from ai_dev_toolkit.profiles.engine import ProfileRegistry, ProfileCycleError
registry = ProfileRegistry()
composite = registry.compose_profiles(['python', 'docker'])
print('Composed tools:', composite.required_tools)
assert 'python' in composite.required_tools
assert 'docker' in composite.required_tools
print('Profile composition OK')
"
```
*Expected*: Successfully composes Python and Docker profiles without duplicates.

### Scenario 3.2: Template Rendering
```bash
uv run python -c "
from ai_dev_toolkit.templates.engine import TemplateEngine
from ai_dev_toolkit.templates.models import RenderContext

engine = TemplateEngine()
context = RenderContext(
    project_name='my-awesome-project',
    profiles=['python', 'docker'],
    tools=['python', 'uv', 'docker'],
    agents=['copilot', 'claude'],
)
output = engine.render_template('README.md.j2', context)
print('Rendered length:', len(output))
assert 'my-awesome-project' in output
assert '{{' not in output
print('Template render OK')
"
```
*Expected*: Cleanly renders `README.md.j2` with injected context and zero un-rendered tags.

---

## 4. Test Suite Execution

Run all rules, profiles, and template tests:
```bash
uv run pytest tests/test_rules.py tests/test_profiles.py tests/test_templates.py tests/test_list_cli.py
```
*Expected*: 100% of tests pass.

