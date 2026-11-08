# Interface Contract: Profile Engine

**Component**: `ai_dev_toolkit.profiles`  
**Specification**: SPEC-004  
**Version**: `1.0.0`  

---

## 1. Profile Registry & Composition API

```python
from ai_dev_toolkit.profiles.models import CompositeProfile, TechnologyProfile

class ProfileError(Exception):
    """Base exception for profile operations."""

class ProfileCycleError(ProfileError):
    """Raised when circular inheritance is detected between profiles."""

class ProfileRegistry:
    """Manages technology profiles, inheritance resolution, and multi-profile composition."""

    def __init__(self, profiles: list[TechnologyProfile] | None = None) -> None:
        """Initializes with 5 core profiles (python, node, docker, cloud, ml) or custom list."""
        ...

    def list_profiles(self) -> list[TechnologyProfile]:
        """Returns list of registered profiles."""
        ...

    def get_profile(self, name: str) -> TechnologyProfile:
        """Retrieves profile by name. Raises KeyError if not found."""
        ...

    def compose_profiles(self, profile_names: list[str]) -> CompositeProfile:
        """
        Recursively resolves inheritance for all specified profiles,
        checks for cyclic dependencies (raising ProfileCycleError),
        and returns deduplicated CompositeProfile.
        """
        ...
```

