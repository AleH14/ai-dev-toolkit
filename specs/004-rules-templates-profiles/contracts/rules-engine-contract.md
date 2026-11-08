# Interface Contract: Rules Engine

**Component**: `ai_dev_toolkit.rules`  
**Specification**: SPEC-004  
**Version**: `1.0.0`  

---

## 1. Rules Registry API

```python
from ai_dev_toolkit.rules.models import Rule, RuleDomain

class RulesRegistry:
    """Manages indexing, filtering, and validation of canonical rules."""

    def __init__(self, rules: list[Rule] | None = None) -> None:
        """Initializes registry with default core rules or custom list."""
        ...

    def list_rules(
        self,
        domain: RuleDomain | None = None,
        tag: str | None = None,
    ) -> list[Rule]:
        """Returns filtered list of canonical rules."""
        ...

    def get_rule(self, rule_id: str) -> Rule:
        """Retrieves a single rule by ID. Raises KeyError if not found."""
        ...

    def validate_rules(self, rule_ids: list[str]) -> list[str]:
        """Validates that all specified rule IDs exist. Returns list of missing IDs."""
        ...
```

