"""Profile registry, composition engine, and cycle detection."""

from typing import TYPE_CHECKING

from ai_dev_toolkit.profiles.definitions import STANDARD_PROFILES
from ai_dev_toolkit.profiles.models import CompositeProfile, TechnologyProfile

if TYPE_CHECKING:
    from ai_dev_toolkit.rules.registry import RulesRegistry


class ProfileError(Exception):
    """Base exception for profile operations."""


class ProfileCycleError(ProfileError):
    """Raised when circular inheritance is detected between profiles."""


class ProfileRegistry:
    """Manages technology profiles, inheritance resolution, and multi-profile composition."""

    def __init__(self, profiles: list[TechnologyProfile] | None = None) -> None:
        """Initialize with standard profiles or custom list."""
        self._profiles: dict[str, TechnologyProfile] = {}
        profile_list = STANDARD_PROFILES if profiles is None else profiles
        for profile in profile_list:
            self._profiles[profile.name] = profile

    def list_profiles(self) -> list[TechnologyProfile]:
        """Return list of registered profiles."""
        return list(self._profiles.values())

    def get_profile(self, name: str) -> TechnologyProfile:
        """Retrieve profile by name. Raise KeyError if not found."""
        if name not in self._profiles:
            raise KeyError(f"Profile not found: '{name}'")
        return self._profiles[name]

    def compose_profiles(self, profile_names: list[str]) -> CompositeProfile:
        """Recursively resolve inheritance for all specified profiles with cycle detection."""
        resolved_order: list[TechnologyProfile] = []
        visited: set[str] = set()
        visiting: set[str] = set()

        def visit(pid: str) -> None:
            if pid in visiting:
                raise ProfileCycleError(f"Circular dependency detected in profile: '{pid}'")
            if pid not in visited:
                visiting.add(pid)
                if pid not in self._profiles:
                    raise KeyError(f"Unknown profile: '{pid}'")
                profile = self._profiles[pid]
                for ext in profile.extends:
                    visit(ext)
                visiting.remove(pid)
                visited.add(pid)
                resolved_order.append(profile)

        for pid in profile_names:
            visit(pid)

        def deduplicate(items_nested: list[list[str]]) -> list[str]:
            seen: set[str] = set()
            result: list[str] = []
            for sublist in items_nested:
                for item in sublist:
                    if item not in seen:
                        seen.add(item)
                        result.append(item)
            return result

        rules = deduplicate([p.included_rules for p in resolved_order])
        tools = deduplicate([p.required_tools for p in resolved_order])
        templates = deduplicate([p.default_templates for p in resolved_order])
        skills = deduplicate([p.suggested_skills for p in resolved_order])

        return CompositeProfile(
            source_profiles=list(profile_names),
            included_rules=rules,
            required_tools=tools,
            default_templates=templates,
            suggested_skills=skills,
        )

    def detect_collisions(
        self,
        composite: CompositeProfile,
        rules_registry: "RulesRegistry | None" = None,
    ) -> list[str]:
        """Detect invalid, missing, or contradictory rules in a composite profile.

        Returns:
            List of warning/collision descriptions.
        """
        warnings: list[str] = []
        if rules_registry is not None:
            missing = rules_registry.validate_rules(composite.included_rules)
            for m in missing:
                warnings.append(
                    f"Referenced rule '{m}' is not registered in the canonical rules registry."
                )
        return warnings
