"""Comprehensive unit, contract, and CLI tests for the synchronization engine (SPEC-007)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from typer.testing import CliRunner

from ai_dev_toolkit.cli.main import app
from ai_dev_toolkit.init.models import InitOptions
from ai_dev_toolkit.init.orchestrator import InitOrchestrator
from ai_dev_toolkit.sync.engine import SyncEngine
from ai_dev_toolkit.sync.models import (
    DriftStatus,
    SyncAction,
    SyncError,
    SyncOptions,
    SyncReport,
    SyncStrategy,
)


def _init_repo(
    target: Path,
    profiles: list[str] | None = None,
    agents: list[str] | None = None,
) -> None:
    """Helper to bootstrap a clean repository using InitOrchestrator."""
    InitOrchestrator().initialize(
        InitOptions(
            target_dir=target,
            project_name=target.name,
            profiles=profiles or ["python"],
            agents=agents or ["copilot"],
        )
    )


class TestSyncEngine:
    """Unit and contract tests for SyncEngine 3-way reconciliation."""

    def test_uninitialized_directory_raises_sync_error(self, tmp_path: Path) -> None:
        engine = SyncEngine()
        options = SyncOptions(target_dir=tmp_path)
        try:
            engine.synchronize(options)
            assert False, "Expected SyncError"
        except SyncError as exc:
            assert exc.exit_code == 2
            assert "not initialized" in str(exc)

    def test_clean_repo_is_in_sync(self, tmp_path: Path) -> None:
        target = tmp_path / "clean-repo"
        _init_repo(target)

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target))

        assert report.is_in_sync is True
        assert report.synced_count == 0
        assert report.conflict_count == 0
        assert report.skipped_count >= 3
        for f in report.files:
            assert f.status == DriftStatus.UNCHANGED
            assert f.action == SyncAction.SKIPPED

    def test_upstream_update_application(self, tmp_path: Path) -> None:
        target = tmp_path / "upstream-update-repo"
        _init_repo(target)

        # Simulate that the manifest and disk file were initialized with older content
        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))

        old_content = "# Older Version\n"
        old_hash = hashlib.sha256(old_content.encode("utf-8")).hexdigest()
        (target / "README.md").write_text(old_content, encoding="utf-8")
        manifest_data["files"]["README.md"]["sha256"] = old_hash
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target))

        assert report.synced_count >= 1
        readme_res = next(f for f in report.files if str(f.path) == "README.md")
        assert readme_res.status == DriftStatus.UPSTREAM_UPDATE
        assert readme_res.action == SyncAction.SYNCED
        # Disk content must be refreshed
        assert (target / "README.md").read_text(encoding="utf-8") != old_content

    def test_dry_run_zero_disk_mutation(self, tmp_path: Path) -> None:
        target = tmp_path / "dry-run-repo"
        _init_repo(target)

        # Simulate upstream update on README
        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        old_content = "# Preserved in dry-run\n"
        old_hash = hashlib.sha256(old_content.encode("utf-8")).hexdigest()
        (target / "README.md").write_text(old_content, encoding="utf-8")
        manifest_data["files"]["README.md"]["sha256"] = old_hash
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target, dry_run=True))

        assert report.dry_run is True
        assert report.synced_count >= 1
        # Crucial: local disk file MUST NOT have changed
        assert (target / "README.md").read_text(encoding="utf-8") == old_content

    def test_local_modified_preserved_without_conflict(self, tmp_path: Path) -> None:
        target = tmp_path / "local-mod-repo"
        _init_repo(target)

        # Developer edits README locally, but upstream hasn't changed (upstream matches base)
        custom_text = "# Custom Developer Documentation\n"
        (target / "README.md").write_text(custom_text, encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target))

        readme_res = next(f for f in report.files if str(f.path) == "README.md")
        assert readme_res.status == DriftStatus.LOCAL_MODIFIED
        assert readme_res.action == SyncAction.PRESERVED
        assert (target / "README.md").read_text(encoding="utf-8") == custom_text

    def test_conflict_incoming_strategy(self, tmp_path: Path) -> None:
        target = tmp_path / "conflict-incoming-repo"
        _init_repo(target)

        # 3-Way Conflict: local modified AND upstream differs from base
        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_data["files"]["README.md"]["sha256"] = "stale-base-hash"
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

        user_content = "# User edits that must be kept safe\n"
        (target / "README.md").write_text(user_content, encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target, strategy=SyncStrategy.INCOMING))

        assert report.conflict_count >= 1
        readme_res = next(f for f in report.files if str(f.path) == "README.md")
        assert readme_res.status == DriftStatus.CONFLICT
        assert readme_res.action == SyncAction.CONFLICT_INCOMING

        # Local file preserved
        assert (target / "README.md").read_text(encoding="utf-8") == user_content
        # .incoming file written
        assert (target / "README.md.incoming").is_file()

    def test_conflict_backup_strategy_with_force(self, tmp_path: Path) -> None:
        target = tmp_path / "conflict-force-repo"
        _init_repo(target)

        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_data["files"]["README.md"]["sha256"] = "stale-base-hash"
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

        user_content = "# User content to be backed up\n"
        (target / "README.md").write_text(user_content, encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target, force=True))

        assert report.conflict_count >= 1
        readme_res = next(f for f in report.files if str(f.path) == "README.md")
        assert readme_res.status == DriftStatus.CONFLICT
        assert readme_res.action == SyncAction.CONFLICT_BACKUP

        # .bak file created containing user content
        assert (target / "README.md.bak").is_file()
        assert (target / "README.md.bak").read_text(encoding="utf-8") == user_content
        # README.md overwritten with upstream
        assert (target / "README.md").read_text(encoding="utf-8") != user_content

    def test_conflict_keep_strategy(self, tmp_path: Path) -> None:
        target = tmp_path / "conflict-keep-repo"
        _init_repo(target)

        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_data["files"]["README.md"]["sha256"] = "stale-base-hash"
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")

        user_content = "# Keep this forever\n"
        (target / "README.md").write_text(user_content, encoding="utf-8")

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target, strategy=SyncStrategy.KEEP))

        readme_res = next(f for f in report.files if str(f.path) == "README.md")
        assert readme_res.status == DriftStatus.CONFLICT
        assert readme_res.action == SyncAction.PRESERVED
        assert (target / "README.md").read_text(encoding="utf-8") == user_content
        assert not (target / "README.md.incoming").exists()

    def test_missing_local_file_restoration(self, tmp_path: Path) -> None:
        target = tmp_path / "restore-repo"
        _init_repo(target)

        # Delete local README
        (target / "README.md").unlink()

        engine = SyncEngine()
        report = engine.synchronize(SyncOptions(target_dir=target))

        assert report.recreated_count >= 1
        assert (target / "README.md").is_file()


class TestSyncCLI:
    """CLI tests for `ai sync`."""

    def test_cli_sync_help(self, cli_runner: CliRunner) -> None:
        result = cli_runner.invoke(app, ["sync", "--help"])
        assert result.exit_code == 0
        assert "--dry-run" in result.stdout
        assert "--check" in result.stdout
        assert "--force" in result.stdout or "-f" in result.stdout
        assert "--strategy" in result.stdout
        assert "--json" in result.stdout

    def test_cli_uninitialized_directory(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(app, ["sync", str(tmp_path)])
        assert result.exit_code == 2
        combined = result.stdout + result.stderr
        assert "initialized" in combined

    def test_cli_uninitialized_directory_json(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        result = cli_runner.invoke(app, ["sync", "--json", str(tmp_path)])
        assert result.exit_code == 2
        data = json.loads(result.stdout)
        assert "error" in data
        assert "not initialized" in data["error"]

    def test_cli_invalid_strategy(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "invalid-strat-repo"
        _init_repo(target)
        result = cli_runner.invoke(app, ["sync", "--strategy", "invalid-strat", str(target)])
        assert result.exit_code == 2
        assert "Invalid strategy" in result.stdout or "Invalid strategy" in result.stderr

    def test_cli_clean_sync_table(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "cli-clean-repo"
        _init_repo(target)
        result = cli_runner.invoke(app, ["sync", str(target)])
        assert result.exit_code == 0
        assert "SYNCHRONIZED" in result.stdout
        assert "skipped" in result.stdout

    def test_cli_clean_sync_json(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "cli-clean-json"
        _init_repo(target)
        result = cli_runner.invoke(app, ["sync", "--json", str(target)])
        assert result.exit_code == 0
        data = json.loads(result.stdout)
        report = SyncReport.model_validate(data)
        assert report.is_in_sync is True
        assert len(report.files) >= 3

    def test_cli_check_clean_repo(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "cli-check-clean"
        _init_repo(target)
        result = cli_runner.invoke(app, ["sync", "--check", str(target)])
        assert result.exit_code == 0

    def test_cli_check_drifted_repo_exits_code_1(
        self, cli_runner: CliRunner, tmp_path: Path
    ) -> None:
        target = tmp_path / "cli-check-drifted"
        _init_repo(target)

        # Trigger drift by modifying local content on disk
        (target / "README.md").write_text("# Drifted local content\n", encoding="utf-8")

        result = cli_runner.invoke(app, ["sync", "--check", str(target)])
        assert result.exit_code == 1

    def test_cli_conflict_incoming_advisory(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        target = tmp_path / "cli-conflict-repo"
        _init_repo(target)

        # Modify local & stale base
        manifest_path = target / ".ai" / "sync-manifest.json"
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_data["files"]["README.md"]["sha256"] = "stale-hash"
        manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")
        (target / "README.md").write_text("# Conflicting text\n", encoding="utf-8")

        result = cli_runner.invoke(app, ["sync", str(target)])
        assert result.exit_code == 0
        assert "Conflict Advisory" in result.stdout
        assert (target / "README.md.incoming").is_file()
