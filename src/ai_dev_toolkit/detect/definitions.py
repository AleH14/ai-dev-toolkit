"""Registry of standard developer tool definitions."""

from __future__ import annotations

from ai_dev_toolkit.detect.models import ToolDefinition

CORE_TOOL_DEFINITIONS: list[ToolDefinition] = [
    ToolDefinition(
        id="git",
        display_name="Git",
        executable_candidates=["git"],
        version_args=["--version"],
        version_regex=r"git version (\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://git-scm.com/downloads",
        suggested_install_command="sudo apt install git  # or brew install git",
        is_core=True,
    ),
    ToolDefinition(
        id="gh",
        display_name="GitHub CLI",
        executable_candidates=["gh"],
        version_args=["--version"],
        version_regex=r"gh version (\d+\.\d+(?:\.\d+)?)",
        auth_args=["auth", "status"],
        install_guide_url="https://cli.github.com/",
        suggested_install_command="brew install gh  # or sudo apt install gh",
        is_core=False,
    ),
    ToolDefinition(
        id="docker",
        display_name="Docker",
        executable_candidates=["docker"],
        version_args=["--version"],
        version_regex=r"Docker version (\d+\.\d+(?:\.\d+)?)",
        operational_args=["info"],
        install_guide_url="https://docs.docker.com/get-docker/",
        suggested_install_command="Install Docker Desktop or docker-ce",
        is_core=False,
    ),
    ToolDefinition(
        id="docker-compose",
        display_name="Docker Compose",
        executable_candidates=["docker", "docker-compose"],
        version_args=["compose", "version"],
        version_regex=r"(?:Docker Compose version v?|version )(\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://docs.docker.com/compose/install/",
        suggested_install_command="docker compose is bundled with modern Docker",
        is_core=False,
    ),
    ToolDefinition(
        id="python",
        display_name="Python",
        executable_candidates=["python3", "python"],
        version_args=["--version"],
        version_regex=r"Python (\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://www.python.org/downloads/",
        suggested_install_command="uv python install 3.12",
        is_core=True,
    ),
    ToolDefinition(
        id="node",
        display_name="Node.js",
        executable_candidates=["node"],
        version_args=["--version"],
        version_regex=r"v?(\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://nodejs.org/",
        suggested_install_command="nvm install --lts  # or brew install node",
        is_core=False,
    ),
    ToolDefinition(
        id="npm",
        display_name="npm",
        executable_candidates=["npm"],
        version_args=["--version"],
        version_regex=r"(\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://docs.npmjs.com/downloading-and-installing-node-js-and-npm",
        suggested_install_command="npm is bundled with Node.js",
        is_core=False,
    ),
    ToolDefinition(
        id="uv",
        display_name="Astral uv",
        executable_candidates=["uv"],
        version_args=["--version"],
        version_regex=r"uv (\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://docs.astral.sh/uv/",
        suggested_install_command="curl -LsSf https://astral.sh/uv/install.sh | sh",
        is_core=True,
    ),
    ToolDefinition(
        id="aws",
        display_name="AWS CLI",
        executable_candidates=["aws"],
        version_args=["--version"],
        version_regex=r"aws-cli/(\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://aws.amazon.com/cli/",
        suggested_install_command="Install AWS CLI v2 via official installer",
        is_core=False,
    ),
    ToolDefinition(
        id="terraform",
        display_name="Terraform",
        executable_candidates=["terraform"],
        version_args=["version"],
        version_regex=r"Terraform v?(\d+\.\d+(?:\.\d+)?)",
        install_guide_url="https://developer.hashicorp.com/terraform/install",
        suggested_install_command="brew install terraform  # or HashiCorp repo",
        is_core=False,
    ),
]


def get_default_tool_definitions() -> list[ToolDefinition]:
    """Returns a fresh copy of standard core tool definitions."""
    return list(CORE_TOOL_DEFINITIONS)
