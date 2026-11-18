"""Comprehensive tests for the project initialization workflow (SPEC-006)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from ai_dev_toolkit.cli.main import app
from ai_dev_toolkit.init.detector import TraitDetector
from ai_dev_toolkit.init.models import (
    FileAction,
    InitError,
    InitializationReport,
    InitOptions,
    SyncManifest,
)
from ai_dev_toolkit.init.orchestrator import InitOrchestrator


class TestTraitDetector:
    """Tests for TraitDetector file marker inspections."""

    def test_detect_traits_empty_dir(self, tmp_path: Path) -> None:
        detector = TraitDetector()
        traits = detector.detect_traits(tmp_path)
        assert traits == []

    def test_detect_traits_python(self, tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").touch()
        detector = TraitDetector()
        traits = detector.detect_traits(tmp_path)
        assert len(traits) == 1
        assert traits[0].recommended_profile == "python"
        assert traits[0].marker_file == "pyproject.toml"

    def test_detect_traits_node_and_docker(self, tmp_path: Path) -> None:
        (tmp_path / "package.json").touch()
        (tmp_path / "Dockerfile").touch()
        detector = TraitDetector()
        traits = detector.detect_traits(tmp_path)
        profiles = {t.recommended_profile for t in traits}
        assert "node" in profiles
        assert "docker" in profiles


class TestInitOrchestrator:
    """Tests for InitOrchestrator 11-step bootstrapping lifecycle."""

    def test_bootstrap_standard_project(self, tmp_path: Path) -> None:
        target = tmp_path / "my-service"
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            project_name="my-service",
            profiles=["python", "docker"],
            agents=["copilot", "claude"],
        )

        report = orchestrator.initialize(options)

        assert report.dry_run is False
        assert report.project_name == "my-service"
        assert report.created_count >= 4
        assert report.skipped_count == 0
        assert report.backed_up_count == 0

        # Verify disk artifacts
        assert (target / "README.md").is_file()
        assert (target / "AGENTS.md").is_file()
        assert (target / "specs" / "spec-template.md").is_file()
        assert (target / ".github" / "copilot-instructions.md").is_file()
        assert (target / "CLAUDE.md").is_file()
        assert (target / ".ai" / "sync-manifest.json").is_file()
        assert (target / ".ai" / "config.yaml").is_file()

        # Verify manifest content & sha256 checksums
        manifest_raw = (target / ".ai" / "sync-manifest.json").read_text(encoding="utf-8")
        manifest = SyncManifest.model_validate_json(manifest_raw)
        assert manifest.project_name == "my-service"
        assert manifest.active_profiles == ["python", "docker"]
        assert manifest.active_agents == ["copilot", "claude"]
        assert "README.md" in manifest.files
        assert "specs/spec-template.md" in manifest.files
        assert ".github/copilot-instructions.md" in manifest.files

    def test_idempotent_reexecution(self, tmp_path: Path) -> None:
        target = tmp_path / "idempotent-test"
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            project_name="idempotent-test",
            profiles=["python"],
            agents=["copilot"],
        )

        r1 = orchestrator.initialize(options)
        assert r1.created_count >= 3

        # Second run without force: all files should be skipped
        r2 = orchestrator.initialize(options)
        assert r2.created_count == 0
        assert r2.skipped_count == r1.created_count
        assert r2.backed_up_count == 0

    def test_non_destructive_file_preservation(self, tmp_path: Path) -> None:
        target = tmp_path / "preserve-test"
        target.mkdir(parents=True, exist_ok=True)
        readme = target / "README.md"
        readme.write_text("# Custom Existing Content\n", encoding="utf-8")

        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            profiles=["python"],
            agents=["copilot"],
            force=False,
        )

        report = orchestrator.initialize(options)
        readme_op = next(op for op in report.operations if str(op.path) == "README.md")
        assert readme_op.action == FileAction.SKIPPED
        assert "preserved without --force" in readme_op.detail
        # Existing file content must be preserved
        assert readme.read_text(encoding="utf-8") == "# Custom Existing Content\n"

    def test_force_overwrite_creates_backup(self, tmp_path: Path) -> None:
        target = tmp_path / "force-test"
        target.mkdir(parents=True, exist_ok=True)
        readme = target / "README.md"
        readme.write_text("# Pre-existing manual readme\n", encoding="utf-8")

        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            profiles=["python"],
            agents=["copilot"],
            force=True,
        )

        report = orchestrator.initialize(options)
        assert report.backed_up_count >= 1

        bak_file = target / "README.md.bak"
        assert bak_file.is_file()
        assert bak_file.read_text(encoding="utf-8") == "# Pre-existing manual readme\n"
        assert readme.read_text(encoding="utf-8") != "# Pre-existing manual readme\n"

    def test_dry_run_zero_disk_mutation(self, tmp_path: Path) -> None:
        target = tmp_path / "dry-run-test"
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            profiles=["python"],
            agents=["copilot"],
            dry_run=True,
        )

        report = orchestrator.initialize(options)
        assert report.dry_run is True
        assert report.created_count >= 3
        assert report.manifest_path is None
        assert report.config_path is None
        # Directory must not even be created
        assert not target.exists()

    def test_all_agents_selection(self, tmp_path: Path) -> None:
        target = tmp_path / "all-agents-test"
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=target,
            profiles=["python"],
            all_agents=True,
        )

        report = orchestrator.initialize(options)
        assert len(report.agents) == 5
        assert set(report.agents) == {"copilot", "claude", "codex", "antigravity", "devin"}

        # Check agent files exist
        assert (target / ".github" / "copilot-instructions.md").is_file()
        assert (target / "CLAUDE.md").is_file()
        assert (target / ".codex" / "instructions.md").is_file()
        assert (target / ".devin" / "instructions.md").is_file()
        assert (target / "AGENTS.md").is_file()

    def test_unknown_profile_raises_init_error(self, tmp_path: Path) -> None:
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=tmp_path,
            profiles=["unknown-profile-slug"],
        )
        try:
            orchestrator.initialize(options)
            assert False, "Expected InitError"
        except InitError as e:
            assert e.exit_code == 2
            assert "Unknown technology profile" in str(e)

    def test_unknown_agent_raises_init_error(self, tmp_path: Path) -> None:
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=tmp_path,
            agents=["unknown-agent-slug"],
        )
        try:
            orchestrator.initialize(options)
            assert False, "Expected InitError"
        except InitError as e:
            assert e.exit_code == 2
            assert "Unknown agent adapters" in str(e)

    def test_permission_error_raises_init_error(self, tmp_path: Path) -> None:
        orchestrator = InitOrchestrator()
        options = InitOptions(
            target_dir=tmp_path / "nonexistent",
        )
        with patch.object(Path, "mkdir", side_effect=OSError("Permission denied")):
            try:
                orchestrator.initialize(options)
                assert False, "Expected InitError"
            except InitError as e:
                assert e.exit_code == 1
                assert "Permission denied" in str(e)


class TestInitCLI:
    """Tests for the `ai init` command line interface."""

    def test_cli_help(self, cli_runner: CliRunner) -> None:
        result = cli_runner.invoke(app, ["init", "--help"])
        assert result.exit_code == 0
        assert "--profile" in result.stdout or "-p" in result.stdout
        assert "--agent" in result.stdout or "-a" in result.stdout
        assert "--all-agents" in result.stdout
        assert "--dry-run" in result.stdout
        assert "--force" in result.stdout or "-f" in result.stdout
        assert "--json" in result.stdout

    def test_cli_dry_run_table(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(
            app,
            ["init", "--dry-run", "--profile", "python", "--agent", "copilot", str(tmp_path)],
        )
        assert result.exit_code == 0
        assert "DRY-RUN PREVIEW" in result.stdout
        assert "copilot" in result.stdout
        assert not (tmp_path / "README.md").exists()

    def test_cli_dry_run_json(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(
            app,
            [
                "init",
                "--dry-run",
                "--profile",
                "python",
                "--agent",
                "copilot",
                "--json",
                str(tmp_path),
            ],
        )
        assert result.exit_code == 0
        data = json.loads(result.stdout)
        report = InitializationReport.model_validate(data)
        assert report.dry_run is True
        assert report.profiles == ["python"]
        assert report.agents == ["copilot"]
        assert len(report.operations) >= 3

    def test_cli_live_init(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "live-project"
        result = cli_runner.invoke(
            app,
            [
                "init",
                "--profile",
                "python",
                "--profile",
                "docker",
                "--agent",
                "copilot",
                "--name",
                "custom-proj",
                str(target),
            ],
        )
        assert result.exit_code == 0
        assert "INITIALIZED" in result.stdout
        assert (target / "README.md").is_file()
        assert (target / ".ai" / "sync-manifest.json").is_file()

    def test_cli_invalid_profile(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(
            app,
            ["init", "--profile", "nonexistent-profile", str(tmp_path)],
        )
        assert result.exit_code == 2
        combined = result.stdout + result.stderr
        assert "Unknown technology profile" in combined

    def test_cli_invalid_agent(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(
            app,
            ["init", "--agent", "nonexistent-agent", str(tmp_path)],
        )
        assert result.exit_code == 2
        combined = result.stdout + result.stderr
        assert "Unknown agent adapters" in combined

    def test_cli_invalid_profile_json(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(
            app,
            ["init", "--profile", "nonexistent-profile", "--json", str(tmp_path)],
        )
        assert result.exit_code == 2
        data = json.loads(result.stdout)
        assert "error" in data
        assert "nonexistent-profile" in data["error"]

    def test_cli_trait_discovery_fallback(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        # Create pyproject.toml marker
        (tmp_path / "pyproject.toml").touch()
        result = cli_runner.invoke(
            app,
            ["init", "--dry-run", "--json", str(tmp_path)],
        )
        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert "python" in data["profiles"]
