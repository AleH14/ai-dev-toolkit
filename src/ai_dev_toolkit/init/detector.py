"""Trait detection engine for discovering technology stacks."""

from pathlib import Path

from ai_dev_toolkit.init.models import DiscoveredTrait

MARKER_PROFILES: list[tuple[str, str, str]] = [
    ("pyproject.toml", "python", "Python project configuration"),
    ("uv.lock", "python", "Astral uv lockfile"),
    ("requirements.txt", "python", "Python pip requirements"),
    ("setup.py", "python", "Python setup script"),
    ("package.json", "node", "Node.js package manifest"),
    ("package-lock.json", "node", "npm lockfile"),
    ("pnpm-lock.yaml", "node", "pnpm lockfile"),
    ("yarn.lock", "node", "Yarn lockfile"),
    ("Dockerfile", "docker", "Docker container blueprint"),
    ("docker-compose.yml", "docker", "Docker compose multi-container spec"),
    ("compose.yaml", "docker", "Docker compose specification"),
    ("main.tf", "cloud", "Terraform cloud infrastructure definition"),
]


class TraitDetector:
    """Discovers project technology traits by inspecting file markers."""

    def detect_traits(self, target_dir: Path) -> list[DiscoveredTrait]:
        """Inspect files in target_dir for ecosystem marker files.

        Returns:
            List of DiscoveredTrait matching standard profiles.
        """
        traits: list[DiscoveredTrait] = []
        seen_profiles: set[str] = set()

        if not target_dir.exists() or not target_dir.is_dir():
            return traits

        for marker, profile, desc in MARKER_PROFILES:
            marker_path = target_dir / marker
            if marker_path.exists() and profile not in seen_profiles:
                traits.append(
                    DiscoveredTrait(
                        marker_file=marker,
                        recommended_profile=profile,
                        description=desc,
                    )
                )
                seen_profiles.add(profile)

        return traits

