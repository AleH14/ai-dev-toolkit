"""Unit and contract tests for technology profiles and composition engine."""

import pytest
from pydantic import ValidationError

from ai_dev_toolkit.profiles.definitions import STANDARD_PROFILES
from ai_dev_toolkit.profiles.engine import ProfileCycleError, ProfileRegistry
from ai_dev_toolkit.profiles.models import TechnologyProfile


def test_standard_profiles_count() -> None:
    """Verify all 5 standard technology profiles are defined."""
    assert len(STANDARD_PROFILES) == 5
    names = {p.name for p in STANDARD_PROFILES}
    assert names == {"python", "node", "docker", "cloud", "ml"}
    for profile in STANDARD_PROFILES:
        assert "SPEC.md.j2" in profile.default_templates


def test_profile_model_forbid_extra() -> None:
    """Verify TechnologyProfile forbids extra fields."""
    with pytest.raises(ValidationError):
        TechnologyProfile(
            name="test",
            display_name="Test",
            extra_field="disallowed",  # type: ignore[call-arg]
        )


def test_profile_registry_list_and_get() -> None:
    """Verify listing and retrieving profiles by name."""
    registry = ProfileRegistry()
    assert len(registry.list_profiles()) == 5

    py_profile = registry.get_profile("python")
    assert py_profile.name == "python"
    assert "uv" in py_profile.required_tools

    with pytest.raises(KeyError, match="Profile not found"):
        registry.get_profile("nonexistent")


def test_profile_composition_deduplication() -> None:
    """Verify multi-profile composition deduplicates tools and rules."""
    registry = ProfileRegistry()
    composite = registry.compose_profiles(["python", "docker"])
    assert "python" in composite.required_tools
    assert "uv" in composite.required_tools
    assert "docker" in composite.required_tools
    # Ensure no duplicates in tools
    assert len(composite.required_tools) == len(set(composite.required_tools))
    # Ensure no duplicates in rules
    assert len(composite.included_rules) == len(set(composite.included_rules))


def test_profile_inheritance_resolution() -> None:
    """Verify inheritance resolution (e.g. cloud extends docker)."""
    registry = ProfileRegistry()
    cloud_composite = registry.compose_profiles(["cloud"])
    # Cloud inherits docker's tools
    assert "docker" in cloud_composite.required_tools
    assert "git" in cloud_composite.required_tools


def test_profile_cycle_detection() -> None:
    """Verify circular inheritance raises ProfileCycleError."""
    cyclic_profiles = [
        TechnologyProfile(
            name="profile-a",
            display_name="Profile A",
            extends=["profile-b"],
        ),
        TechnologyProfile(
            name="profile-b",
            display_name="Profile B",
            extends=["profile-a"],
        ),
    ]
    registry = ProfileRegistry(profiles=cyclic_profiles)
    with pytest.raises(ProfileCycleError, match="Circular dependency detected"):
        registry.compose_profiles(["profile-a"])


def test_profile_compose_unknown_profile() -> None:
    """Verify composing unknown profile raises KeyError."""
    registry = ProfileRegistry()
    with pytest.raises(KeyError, match="Unknown profile"):
        registry.compose_profiles(["unknown-profile"])


def test_profile_collision_detection() -> None:
    """Verify detect_collisions identifies missing rules."""
    from ai_dev_toolkit.rules.registry import RulesRegistry

    registry = ProfileRegistry()
    rules_reg = RulesRegistry()
    composite = registry.compose_profiles(["python"])
    # All standard rules exist
    collisions = registry.detect_collisions(composite, rules_registry=rules_reg)
    assert collisions == []

    # Inject an invalid rule to test detection
    composite.included_rules.append("invalid/nonexistent-rule")
    collisions = registry.detect_collisions(composite, rules_registry=rules_reg)
    assert len(collisions) == 1
    assert "invalid/nonexistent-rule" in collisions[0]
