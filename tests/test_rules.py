"""Unit and contract tests for canonical rules and RulesRegistry."""

import pytest
from pydantic import ValidationError

from ai_dev_toolkit.rules.definitions import CANONICAL_RULES
from ai_dev_toolkit.rules.models import Rule, RuleDomain
from ai_dev_toolkit.rules.registry import RulesRegistry


def test_canonical_rules_domains_coverage() -> None:
    """Verify all 8 canonical domains have at least one defined rule."""
    present_domains = {r.domain for r in CANONICAL_RULES}
    assert len(present_domains) == 8
    for domain in RuleDomain:
        assert domain in present_domains


def test_rule_model_forbid_extra() -> None:
    """Verify Rule model forbids extra fields."""
    with pytest.raises(ValidationError):
        Rule(
            id="test/invalid",
            domain=RuleDomain.CORE,
            title="Invalid",
            content="Content",
            extra_field="disallowed",  # type: ignore[call-arg]
        )


def test_rules_registry_default_initialization() -> None:
    """Verify registry initializes with canonical rules by default."""
    registry = RulesRegistry()
    rules = registry.list_rules()
    assert len(rules) == len(CANONICAL_RULES)


def test_rules_registry_get_rule_success_and_failure() -> None:
    """Verify retrieving rules by ID and raising KeyError when absent."""
    registry = RulesRegistry()
    rule = registry.get_rule("git/conventional-commits")
    assert rule.domain == RuleDomain.GIT
    assert "Conventional Commits" in rule.title

    with pytest.raises(KeyError, match="Rule not found"):
        registry.get_rule("nonexistent/rule")


def test_rules_registry_filter_by_domain() -> None:
    """Verify filtering rules by domain."""
    registry = RulesRegistry()
    git_rules = registry.list_rules(domain=RuleDomain.GIT)
    assert len(git_rules) >= 2
    assert all(r.domain == RuleDomain.GIT for r in git_rules)

    testing_rules = registry.list_rules(domain=RuleDomain.TESTING)
    assert len(testing_rules) >= 2
    assert all(r.domain == RuleDomain.TESTING for r in testing_rules)


def test_rules_registry_filter_by_tag() -> None:
    """Verify filtering rules by tag."""
    registry = RulesRegistry()
    tdd_rules = registry.list_rules(tag="tdd")
    assert len(tdd_rules) >= 1
    assert all("tdd" in r.tags for r in tdd_rules)


def test_rules_registry_validate_rules() -> None:
    """Verify rule ID validation returns list of missing IDs."""
    registry = RulesRegistry()
    missing = registry.validate_rules(
        ["git/conventional-commits", "unknown/rule-one", "unknown/rule-two"]
    )
    assert missing == ["unknown/rule-one", "unknown/rule-two"]
    assert registry.validate_rules(["git/conventional-commits"]) == []

