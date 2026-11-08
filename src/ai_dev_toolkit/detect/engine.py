"""Detection engine coordinating tool probes and environment assessment."""

from __future__ import annotations

import platform
import re
import sys
from pathlib import Path

from ai_dev_toolkit.detect.definitions import get_default_tool_definitions
from ai_dev_toolkit.detect.models import (
    EnvironmentReport,
    HealthScore,
    SystemMetadata,
    ToolDefinition,
    ToolDetectionResult,
    ToolStatus,
)
from ai_dev_toolkit.detect.runner import execute_probe, resolve_executable


class DetectEngine:
    """Coordinates cross-platform tool detection, status evaluation, and health reporting."""

    def __init__(self, tools: list[ToolDefinition] | None = None) -> None:
        definitions = tools if tools is not None else get_default_tool_definitions()
        self._tools: dict[str, ToolDefinition] = {tool.id: tool for tool in definitions}

    def get_registered_tool_ids(self) -> list[str]:
        """Returns sorted list of registered tool identifiers."""
        return sorted(self._tools.keys())

    def probe_tool(self, tool_id: str, timeout_sec: float = 5.0) -> ToolDetectionResult:
        """Executes inspection of a single registered tool."""
        if tool_id not in self._tools:
            raise KeyError(f"Tool '{tool_id}' is not registered in detection engine")

        defn = self._tools[tool_id]
        exe_path = resolve_executable(defn.executable_candidates)

        if not exe_path:
            return ToolDetectionResult(
                tool_id=defn.id,
                display_name=defn.display_name,
                status=ToolStatus.NOT_INSTALLED,
                details="Executable not found on system PATH",
                install_guide_url=defn.install_guide_url,
                suggested_install_command=defn.suggested_install_command,
            )

        # Handle candidate-dependent version arguments (e.g. docker compose vs docker-compose)
        version_args = defn.version_args
        if defn.id == "docker-compose" and exe_path.name.startswith("docker-compose"):
            version_args = ["--version"]

        rc, output, err = execute_probe(exe_path, version_args, timeout_sec=timeout_sec)

        if err is not None:
            return ToolDetectionResult(
                tool_id=defn.id,
                display_name=defn.display_name,
                status=ToolStatus.INCONCLUSIVE,
                executable_path=exe_path,
                error_message=err,
                details=f"Version check failed: {err}",
                install_guide_url=defn.install_guide_url,
                suggested_install_command=defn.suggested_install_command,
            )

        if rc != 0:
            return ToolDetectionResult(
                tool_id=defn.id,
                display_name=defn.display_name,
                status=ToolStatus.INSTALLED,
                executable_path=exe_path,
                details=f"Installed but returned exit code {rc}",
                install_guide_url=defn.install_guide_url,
                suggested_install_command=defn.suggested_install_command,
            )

        # Parse version
        match = re.search(defn.version_regex, output)
        detected_version = match.group(1) if match else output.splitlines()[0] if output else None

        current_status = ToolStatus.ACCESSIBLE
        auth_status: bool | None = None
        operational = False
        details = f"Accessible ({detected_version})" if detected_version else "Accessible"

        # Check authentication if configured
        if defn.auth_args is not None:
            auth_rc, _, _ = execute_probe(exe_path, defn.auth_args, timeout_sec=timeout_sec)
            auth_status = auth_rc == 0
            if auth_status:
                current_status = ToolStatus.AUTHENTICATED
                details = f"Authenticated ({detected_version})"
            else:
                details = "Accessible, but not authenticated"

        # Check operational readiness if configured
        if defn.operational_args is not None:
            op_rc, _, _ = execute_probe(exe_path, defn.operational_args, timeout_sec=timeout_sec)
            operational = op_rc == 0
            if operational:
                current_status = ToolStatus.OPERATIONAL
                details = f"Operational ({detected_version})"
            else:
                details = f"Accessible ({detected_version}), but daemon/service inactive"
        elif defn.auth_args is None:
            # Standalone tool with successful version execution is operational
            operational = True
            current_status = ToolStatus.OPERATIONAL
            details = f"Operational ({detected_version})"

        return ToolDetectionResult(
            tool_id=defn.id,
            display_name=defn.display_name,
            status=current_status,
            executable_path=exe_path,
            detected_version=detected_version,
            authenticated=auth_status,
            operational=operational,
            details=details,
            install_guide_url=defn.install_guide_url,
            suggested_install_command=defn.suggested_install_command,
        )

    def diagnose_environment(
        self,
        specific_tool: str | None = None,
        timeout_sec: float = 5.0,
    ) -> EnvironmentReport:
        """Probes environment and calculates overall health score."""
        target_ids = [specific_tool] if specific_tool else list(self._tools.keys())

        results = [self.probe_tool(tid, timeout_sec=timeout_sec) for tid in target_ids]

        # Calculate health score
        health = HealthScore.HEALTHY
        for res in results:
            defn = self._tools[res.tool_id]
            if defn.is_core and res.status in {ToolStatus.NOT_INSTALLED, ToolStatus.INCONCLUSIVE}:
                health = HealthScore.CRITICAL
                break
            if res.status in {
                ToolStatus.NOT_INSTALLED,
                ToolStatus.INCONCLUSIVE,
                ToolStatus.INSTALLED,
            }:
                health = HealthScore.WARNING
            elif res.authenticated is False:
                health = HealthScore.WARNING

        metadata = SystemMetadata(
            os=platform.system(),
            release=platform.release(),
            architecture=platform.machine(),
            python_runtime=Path(sys.executable),
            python_version=platform.python_version(),
        )

        return EnvironmentReport(
            system=metadata,
            health_score=health,
            tools=results,
        )
