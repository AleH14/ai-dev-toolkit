# Interface Contract: Agent Adapters

**Component**: `ai_dev_toolkit.adapters`  
**Standard**: Agent Integration Protocol  
**Version**: `1.0.0`  

---

## 1. Abstract Adapter Protocol

Every agent adapter MUST implement the `AgentAdapter` abstract interface defined in `ai_dev_toolkit.adapters.base`:

```python
from abc import ABC, abstractmethod
from pathlib import Path
from pydantic import BaseModel

class AdapterRenderContext(BaseModel):
    project_name: str
    project_root: Path
    selected_profiles: list[str]
    active_rules: list[dict]
    detected_tools: list[dict]
    custom_instructions: str = ""

class GeneratedFile(BaseModel):
    relative_path: Path
    content: str
    description: str
    is_executable: bool = False

class AgentAdapter(ABC):
    @property
    @abstractmethod
    def agent_id(self) -> str:
        """Unique identifier, e.g. 'copilot', 'claude', 'codex'."""
        ...

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Human-readable display name, e.g. 'GitHub Copilot'."""
        ...

    @property
    @abstractmethod
    def target_file_paths(self) -> list[Path]:
        """List of relative file paths managed by this adapter."""
        ...

    @abstractmethod
    def generate_configurations(self, context: AdapterRenderContext) -> list[GeneratedFile]:
        """Synthesize canonical context into target agent file representations."""
        ...
```

---

## 2. Adapter Specifics (Phase 1 Baseline)

### 2.1 GitHub Copilot Adapter (`CopilotAdapter`)
- **Agent ID**: `copilot`
- **Target File**: `.github/copilot-instructions.md`
- **Output Format**: Single structured Markdown file containing:
  - Repository Purpose & Language Baseline
  - Non-negotiable Engineering Standards
  - Test-first principles and command gates
  - Style rules derived from active tech profiles

### 2.2 Claude Code Adapter (`ClaudeAdapter`)
- **Agent ID**: `claude`
- **Target File**: `CLAUDE.md`
- **Output Format**: High-density Markdown instructions tuned for Claude Code CLI:
  - Build, lint, and test commands (`uv run pytest`, `uv run ruff check`)
  - Code architecture guidelines
  - Git commit conventions

### 2.3 OpenAI Codex Adapter (`CodexAdapter`)
- **Agent ID**: `codex`
- **Target File**: `.codex/system-prompt.txt` / `.ai/codex-context.md`
- **Output Format**: Concise system-prompt instructions formatted for completion models.

