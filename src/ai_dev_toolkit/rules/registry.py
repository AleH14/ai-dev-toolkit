"""Rules registry for indexing, filtering, and validating canonical rules."""

from ai_dev_toolkit.rules.definitions import CANONICAL_RULES
from ai_dev_toolkit.rules.models import Rule, RuleDomain


class RulesRegistry:
    """Manages indexing, filtering, and validation of canonical rules."""

    def __init__(self, rules: list[Rule] | None = None) -> None:
        """Initialize registry with default core rules or custom list."""
        self._rules: dict[str, Rule] = {}
        rule_list = CANONICAL_RULES if rules is None else rules
        for rule in rule_list:
            self._rules[rule.id] = rule

    def list_rules(
        self,
        domain: RuleDomain | None = None,
        tag: str | None = None,
    ) -> list[Rule]:
        """Return filtered list of canonical rules."""
        result = list(self._rules.values())
        if domain is not None:
            result = [r for r in result if r.domain == domain]
        if tag is not None:
            result = [r for r in result if tag in r.tags]
        return result

    def get_rule(self, rule_id: str) -> Rule:
        """Retrieve a single rule by ID. Raise KeyError if not found."""
        if rule_id not in self._rules:
            raise KeyError(f"Rule not found: '{rule_id}'")
        return self._rules[rule_id]

    def validate_rules(self, rule_ids: list[str]) -> list[str]:
        """Validate that all specified rule IDs exist. Return list of missing IDs."""
        return [rid for rid in rule_ids if rid not in self._rules]

