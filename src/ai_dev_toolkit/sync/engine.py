"""Core synchronization engine executing 3-way drift detection and safe reconciliation."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import yaml

from ai_dev_toolkit.adapters.models import AdapterContext
from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.init.models import ManifestFileRecord, SyncManifest
from ai_dev_toolkit.profiles.engine import ProfileRegistry
from ai_dev_toolkit.rules.models import Rule
from ai_dev_toolkit.rules.registry import RulesRegistry
from ai_dev_toolkit.sync.models import (
    DriftStatus,
    SyncAction,
    SyncError,
    SyncFileResult,
    SyncOptions,
    SyncReport,
    SyncStrategy,
)
from ai_dev_toolkit.templates.engine import TemplateEngine, TemplateNotFoundError
from ai_dev_toolkit.templates.models import RenderContext


class SyncEngine:
    """Executes 3-way synchronization (Base vs Local vs Upstream) for initialized projects."""

    def __init__(
        self,
        profile_registry: ProfileRegistry | None = None,
        rules_registry: RulesRegistry | None = None,
        template_engine: TemplateEngine | None = None,
        adapter_registry: AdapterRegistry | None = None,
    ) -> None:
        """Initialize sync engine dependencies."""
        self.profile_registry = profile_registry or ProfileRegistry()
        self.rules_registry = rules_registry or RulesRegistry()
        self.template_engine = template_engine or TemplateEngine()
        self.adapter_registry = adapter_registry or AdapterRegistry()

    def synchronize(self, options: SyncOptions) -> SyncReport:
        """Execute 3-way drift analysis and reconciliation.

        Raises:
            SyncError: If project is uninitialized or filesystem errors occur.
        """
        target_dir = options.target_dir.resolve()
        config_path = target_dir / ".ai" / "config.yaml"
        manifest_path = target_dir / ".ai" / "sync-manifest.json"

        if not config_path.is_file() or not manifest_path.is_file():
            raise SyncError(
                f"Repository at '{target_dir}' is not initialized. Run 'ai init' first.",
                exit_code=2,
            )

        # Step 1: Load config & manifest
        try:
            config_raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
        except Exception as exc:
            raise SyncError(
                f"Failed to read project config at '{config_path}': {exc}",
                exit_code=2,
            ) from exc

        project_name = config_raw.get("project_name", target_dir.name or "project")
        profiles = list(config_raw.get("profiles", ["python"]))
        agents = list(config_raw.get("agents", ["copilot", "claude"]))

        try:
            manifest_text = manifest_path.read_text(encoding="utf-8")
            manifest = SyncManifest.model_validate_json(manifest_text)
        except Exception as exc:
            raise SyncError(
                f"Failed to read sync manifest at '{manifest_path}': {exc}", exit_code=2
            ) from exc

        # Step 2: Render upstream canonical blueprints and adapters in-memory
        composite = self.profile_registry.compose_profiles(profiles)
        rules: list[Rule] = []
        for rid in composite.included_rules:
            try:
                rules.append(self.rules_registry.get_rule(rid))
            except KeyError:
                pass

        render_ctx = RenderContext(
            project_name=project_name,
            profiles=profiles,
            tools=composite.required_tools,
            agents=agents,
            rules=rules,
        )

        upstream_content: dict[Path, str] = {}
        upstream_hashes: dict[Path, str] = {}
        upstream_generators: dict[Path, str] = {}

        blueprints_catalog = {b.name: b for b in self.template_engine.list_blueprints()}
        for tmpl_name in composite.default_templates:
            try:
                rendered = self.template_engine.render_template(tmpl_name, render_ctx)
                b_def = blueprints_catalog.get(tmpl_name)
                rel_path = (
                    b_def.target_relative_path if b_def else Path(tmpl_name.removesuffix(".j2"))
                )
                h = hashlib.sha256(rendered.encode("utf-8")).hexdigest()
                upstream_content[rel_path] = rendered
                upstream_hashes[rel_path] = h
                upstream_generators[rel_path] = f"template:{tmpl_name}"
            except TemplateNotFoundError:
                continue

        adapter_ctx = AdapterContext(
            project_name=project_name,
            profiles=profiles,
            tools=composite.required_tools,
            rules=rules,
        )

        for aid in agents:
            try:
                adapter = self.adapter_registry.get_adapter(aid)
                for art in adapter.generate(adapter_ctx):
                    upstream_content[art.target_path] = art.content
                    upstream_hashes[art.target_path] = art.content_hash
                    upstream_generators[art.target_path] = f"adapter:{aid}"
            except KeyError:
                continue

        # Step 3: Compute 3-way drift analysis across all tracked artifacts
        all_paths: set[Path] = {Path(p) for p in manifest.files.keys()} | set(
            upstream_content.keys()
        )
        file_results: list[SyncFileResult] = []

        pending_writes: dict[Path, str] = {}
        pending_backups: dict[Path, str] = {}
        pending_incomings: dict[Path, str] = {}
        manifest_updates: dict[str, str] = {}  # rel_path_str -> new_sha256

        effective_strategy = SyncStrategy.BACKUP if options.force else options.strategy

        for rel_path in sorted(all_paths, key=str):
            rel_str = str(rel_path)
            base_record = manifest.files.get(rel_str)
            base_hash = base_record.sha256 if base_record else None

            full_path = target_dir / rel_path
            if not full_path.exists():
                local_content: str | None = None
                local_hash: str | None = None
            else:
                try:
                    local_content = full_path.read_text(encoding="utf-8", errors="replace")
                    local_hash = hashlib.sha256(local_content.encode("utf-8")).hexdigest()
                except OSError as e:
                    raise SyncError(f"Error reading file '{full_path}': {e}", exit_code=1) from e

            up_content = upstream_content.get(rel_path)
            up_hash = upstream_hashes.get(rel_path)

            if up_hash is None or up_content is None:
                # Upstream template removed or not found
                if local_content is not None:
                    file_results.append(
                        SyncFileResult(
                            path=rel_path,
                            status=DriftStatus.LOCAL_MODIFIED,
                            action=SyncAction.PRESERVED,
                            base_hash=base_hash,
                            local_hash=local_hash,
                            upstream_hash="",
                            detail="Tracked artifact no longer generated upstream; preserved",
                        )
                    )
                continue

            # 3-Way Logic Comparison
            if local_content is None:
                # File deleted locally
                file_results.append(
                    SyncFileResult(
                        path=rel_path,
                        status=DriftStatus.MISSING_LOCAL,
                        action=SyncAction.RECREATED,
                        base_hash=base_hash,
                        local_hash=None,
                        upstream_hash=up_hash,
                        detail="File missing locally; restored from upstream",
                    )
                )
                pending_writes[rel_path] = up_content
                manifest_updates[rel_str] = up_hash

            elif local_hash == up_hash:
                # In perfect sync with upstream
                file_results.append(
                    SyncFileResult(
                        path=rel_path,
                        status=DriftStatus.UNCHANGED,
                        action=SyncAction.SKIPPED,
                        base_hash=base_hash,
                        local_hash=local_hash,
                        upstream_hash=up_hash,
                        detail="File is in sync with upstream standards",
                    )
                )
                if base_hash != up_hash:
                    manifest_updates[rel_str] = up_hash

            elif base_hash is not None and local_hash == base_hash and up_hash != base_hash:
                # Upstream evolved, local was unmodified
                file_results.append(
                    SyncFileResult(
                        path=rel_path,
                        status=DriftStatus.UPSTREAM_UPDATE,
                        action=SyncAction.SYNCED,
                        base_hash=base_hash,
                        local_hash=local_hash,
                        upstream_hash=up_hash,
                        detail="Clean update applied from upstream",
                    )
                )
                pending_writes[rel_path] = up_content
                manifest_updates[rel_str] = up_hash

            elif base_hash is not None and local_hash != base_hash and up_hash == base_hash:
                # Local modified by developer, upstream hasn't changed
                file_results.append(
                    SyncFileResult(
                        path=rel_path,
                        status=DriftStatus.LOCAL_MODIFIED,
                        action=SyncAction.PRESERVED,
                        base_hash=base_hash,
                        local_hash=local_hash,
                        upstream_hash=up_hash,
                        detail="Local user customization preserved without change",
                    )
                )

            else:
                # 3-Way Conflict: Both local and upstream differ from base (or base untracked)
                if effective_strategy == SyncStrategy.BACKUP:
                    file_results.append(
                        SyncFileResult(
                            path=rel_path,
                            status=DriftStatus.CONFLICT,
                            action=SyncAction.CONFLICT_BACKUP,
                            base_hash=base_hash,
                            local_hash=local_hash,
                            upstream_hash=up_hash,
                            detail="Conflict: backed up local edits to .bak and applied upstream",
                        )
                    )
                    bak_path = Path(str(rel_path) + ".bak")
                    pending_backups[bak_path] = local_content
                    pending_writes[rel_path] = up_content
                    manifest_updates[rel_str] = up_hash

                elif effective_strategy == SyncStrategy.KEEP:
                    file_results.append(
                        SyncFileResult(
                            path=rel_path,
                            status=DriftStatus.CONFLICT,
                            action=SyncAction.PRESERVED,
                            base_hash=base_hash,
                            local_hash=local_hash,
                            upstream_hash=up_hash,
                            detail="Conflict: preserved local edits (--strategy keep)",
                        )
                    )
                    if local_hash is not None:
                        manifest_updates[rel_str] = local_hash

                else:
                    # Default: INCOMING
                    file_results.append(
                        SyncFileResult(
                            path=rel_path,
                            status=DriftStatus.CONFLICT,
                            action=SyncAction.CONFLICT_INCOMING,
                            base_hash=base_hash,
                            local_hash=local_hash,
                            upstream_hash=up_hash,
                            detail="Conflict: preserved local edits, wrote upstream to .incoming",
                        )
                    )
                    inc_path = Path(str(rel_path) + ".incoming")
                    pending_incomings[inc_path] = up_content

        # Step 4: Execute disk writes (if not dry_run and not check_only)
        manifest_updated = False
        if not options.dry_run and not options.check_only:
            try:
                for bak_rel, bak_data in pending_backups.items():
                    dest = target_dir / bak_rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(bak_data, encoding="utf-8")

                for inc_rel, inc_data in pending_incomings.items():
                    dest = target_dir / inc_rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(inc_data, encoding="utf-8")

                for w_rel, w_data in pending_writes.items():
                    dest = target_dir / w_rel
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(w_data, encoding="utf-8")

                if manifest_updates:
                    now_iso = datetime.now(UTC).isoformat()
                    manifest.last_synced_at = now_iso
                    for p_str, new_hash in manifest_updates.items():
                        if p_str in manifest.files:
                            manifest.files[p_str].sha256 = new_hash
                        else:
                            generator = upstream_generators.get(Path(p_str), "sync:generated")
                            manifest.files[p_str] = ManifestFileRecord(
                                path=p_str, sha256=new_hash, generator=generator
                            )
                    manifest_path.write_text(
                        manifest.model_dump_json(indent=2) + "\n",
                        encoding="utf-8",
                    )
                    manifest_updated = True
            except OSError as exc:
                raise SyncError(
                    f"Filesystem error during synchronization: {exc}", exit_code=1
                ) from exc

        # Step 5: Build and return report
        synced = sum(1 for f in file_results if f.action == SyncAction.SYNCED)
        skipped = sum(1 for f in file_results if f.action == SyncAction.SKIPPED)
        conflicts = sum(1 for f in file_results if f.status == DriftStatus.CONFLICT)
        preserved = sum(1 for f in file_results if f.action == SyncAction.PRESERVED)
        recreated = sum(1 for f in file_results if f.action == SyncAction.RECREATED)

        is_in_sync = all(f.status == DriftStatus.UNCHANGED for f in file_results)

        return SyncReport(
            project_name=project_name,
            target_dir=target_dir,
            dry_run=options.dry_run,
            check_only=options.check_only,
            is_in_sync=is_in_sync,
            files=file_results,
            synced_count=synced,
            skipped_count=skipped,
            conflict_count=conflicts,
            preserved_count=preserved,
            recreated_count=recreated,
            manifest_updated=manifest_updated,
        )
