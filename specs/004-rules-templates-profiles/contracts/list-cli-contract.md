# Interface Contract: `ai list` CLI Command

**Component**: `ai_dev_toolkit.cli.list_cmd`  
**Specification**: SPEC-004  
**Version**: `1.0.0`  

---

## 1. Command Invocation Synopsis

```text
Usage: ai list [OPTIONS] {profiles|rules|skills|agents}

Arguments:
  CATEGORY  Category of resources to list: profiles, rules, skills, or agents. [required]

Options:
  --domain, -d  Filter rules by domain (core, standards, git, security, testing, documentation, communication, agent_behavior).
  --tag, -t     Filter rules by tag (e.g. 'python', 'security').
  --json        Emit machine-readable JSON list of resources.
  --help, -h    Show this help message and exit.
```

---

## 2. Category Output Schemas

### 2.1 `ai list profiles --json`
```json
[
  {
    "name": "python",
    "display_name": "Python",
    "description": "Python ecosystem standards (uv, pytest, ruff, mypy)",
    "extends": [],
    "included_rules": ["standards/modular-architecture", "testing/strict-tdd"],
    "required_tools": ["python", "uv"],
    "default_templates": ["AGENTS.md.j2", "README.md.j2"],
    "suggested_skills": ["sdd-workflow"]
  }
]
```

### 2.2 `ai list rules --json`
```json
[
  {
    "id": "git/conventional-commits",
    "domain": "git",
    "title": "Conventional Commits Specification",
    "content": "All commit messages MUST follow the Conventional Commits format...",
    "tags": ["git", "standards"],
    "version": "1.0.0",
    "mandatory": true
  }
]
```

### 2.3 `ai list skills --json`
```json
[
  {
    "id": "sdd-workflow",
    "display_name": "Specification-Driven Development",
    "description": "Procedural cycle for spec, plan, tasks, and implement",
    "supported_agents": ["codex", "copilot", "claude"]
  }
]
```

### 2.4 `ai list agents --json`
```json
[
  {
    "id": "copilot",
    "display_name": "GitHub Copilot",
    "config_file_path": ".github/copilot-instructions.md",
    "description": "Native repository instructions for GitHub Copilot"
  }
]
```

