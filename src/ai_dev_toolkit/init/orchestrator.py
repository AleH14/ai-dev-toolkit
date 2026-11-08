"""Project initialization orchestrator executing the 11-step bootstrapping lifecycle."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import yaml

from ai_dev_toolkit.adapters.models import AdapterContext
from ai_dev_toolkit.adapters.registry import AdapterRegistry
from ai_dev_toolkit.init.detector import TraitDetector
from ai_dev_toolkit.init.models import (
    FileAction,
    FileOperation,
    InitError,
    InitializationReport,
    InitOptions,
    ManifestFileRecord,
    SyncManifest,
)
from ai_dev_toolkit.profiles.engine import ProfileRegistry
from ai_dev_toolkit.rules.models import Rule
from ai_dev_toolkit.rules.registry import RulesRegistry
from ai_dev_toolkit.templates.engine import TemplateEngine, TemplateNotFoundError
from ai_dev_toolkit.templates.models import RenderContext


class InitOrchestrator:
    """Executes the 11-step project initialization lifecycle."""

    def __init__(
        self,
        profile_registry: ProfileRegistry | None = None,
        rules_registry: RulesRegistry | None = None,
        template_engine: TemplateEngine | None = None,
        adapter_registry: AdapterRegistry | None = None,
        trait_detector: TraitDetector | None = None,
    ) -> None:
        """Initialize orchestrator dependencies."""
        self.profile_registry = profile_registry or ProfileRegistry()
        self.rules_registry = rules_registry or RulesRegistry()
        self.template_engine = template_engine or TemplateEngine()
        self.adapter_registry = adapter_registry or AdapterRegistry()
        self.trait_detector = trait_detector or TraitDetector()

    def initialize(self, options: InitOptions) -> InitializationReport:
        """Execute the 11-step initialization lifecycle.

        Raises:
            InitError: On permission errors or invalid profile/agent choices.
        """
        # Step 1: Validate target directory
        target_dir = options.target_dir.resolve()
        if not target_dir.exists() and not options.dry_run:
            try:
                target_dir.mkdir(parents=True, exist_ok=True)
            except OSError as e:
                raise InitError(
                    f"Failed to create target directory '{target_dir}': {e}",
                    exit_code=1,
                ) from e

        project_name = options.project_name or target_dir.name or "project"

        # Step 2: Trait discovery & profile selection
        profiles = list(options.profiles)
        if not profiles:
            traits = self.trait_detector.detect_traits(target_dir)
            if traits:
                profiles = [t.recommended_profile for t in traits]
            else:
                profiles = ["python"]

        for p in profiles:
            try:
                self.profile_registry.get_profile(p)
            except KeyError as e:
                available = ", ".join(prof.name for prof in self.profile_registry.list_profiles())
                raise InitError(
                    f"Unknown technology profile: '{p}'. Available profiles: {available}",
                    exit_code=2,
                ) from e

        # Step 3: Agent selection
        if options.all_agents:
            agents = [d.id for d in self.adapter_registry.list_adapters()]
        elif options.agents:
            agents = list(options.agents)
        else:
            agents = ["copilot", "claude"]

        unknown_agents = self.adapter_registry.validate_agent_ids(agents)
        if unknown_agents:
            available = ", ".join(d.id for d in self.adapter_registry.list_adapters())
            joined = ", ".join(unknown_agents)
            raise InitError(
                f"Unknown agent adapters: {joined}. Available agents: {available}",
                exit_code=2,
            )

        # Step 4: Profile composition & canonical rule resolution
        composite = self.profile_registry.compose_profiles(profiles)
        rules: list[Rule] = []
        for rid in composite.included_rules:
            try:
                rules.append(self.rules_registry.get_rule(rid))
            except KeyError:
                pass

        # Step 5 & 6: Blueprints resolution & context creation
        render_ctx = RenderContext(
            project_name=project_name,
            profiles=profiles,
            tools=composite.required_tools,
            agents=agents,
            rules=rules,
        )

        artifacts_content: dict[Path, str] = {}
        artifacts_meta: dict[Path, tuple[str, str]] = {}  # path -> (sha256, generator)

        blueprints_catalog = {b.name: b for b in self.template_engine.list_blueprints()}
        for tmpl_name in composite.default_templates:
            try:
                rendered = self.template_engine.render_template(tmpl_name, render_ctx)
                b_def = blueprints_catalog.get(tmpl_name)
                rel_path = (
                    b_def.target_relative_path if b_def else Path(tmpl_name.removesuffix(".j2"))
                )
                content_hash = hashlib.sha256(rendered.encode("utf-8")).hexdigest()
                artifacts_content[rel_path] = rendered
                artifacts_meta[rel_path] = (
                    content_hash,
                    f"template:{tmpl_name}",
                )
            except TemplateNotFoundError:
                continue

        # Step 7: Agent adapter invocation
        adapter_ctx = AdapterContext(
            project_name=project_name,
            profiles=profiles,
            tools=composite.required_tools,
            rules=rules,
        )

        for aid in agents:
            adapter = self.adapter_registry.get_adapter(aid)
            for art in adapter.generate(adapter_ctx):
                artifacts_content[art.target_path] = art.content
                artifacts_meta[art.target_path] = (
                    art.content_hash,
                    f"adapter:{aid}",
                )

        # Step 8: File action planning (non-destructive comparison)
        operations: list[FileOperation] = []
        pending_writes: dict[Path, str] = {}
        backup_files: dict[Path, str] = {}

        for rel_path, (
            content_hash,
            generator,
        ) in artifacts_meta.items():
            full_path = target_dir / rel_path
            content = artifacts_content[rel_path]

            if not full_path.exists():
                operations.append(
                    FileOperation(
                        path=rel_path,
                        action=FileAction.CREATED,
                        generator=generator,
                        content_hash=content_hash,
                        detail=f"Created from {generator}",
                    )
                )
                pending_writes[rel_path] = content
            else:
                existing_text = full_path.read_text(encoding="utf-8", errors="replace")
                if existing_text == content:
                    operations.append(
                        FileOperation(
                            path=rel_path,
                            action=FileAction.SKIPPED,
                            generator=generator,
                            content_hash=content_hash,
                            detail="Identical file already exists on disk",
                        )
                    )
                elif options.force:
                    bak_path = Path(str(rel_path) + ".bak")
                    bak_hash = hashlib.sha256(existing_text.encode("utf-8")).hexdigest()
                    operations.append(
                        FileOperation(
                            path=bak_path,
                            action=FileAction.BACKED_UP,
                            generator="backup",
                            content_hash=bak_hash,
                            detail=f"Backup of existing {rel_path}",
                        )
                    )
                    backup_files[bak_path] = existing_text

                    operations.append(
                        FileOperation(
                            path=rel_path,
                            action=FileAction.OVERWRITTEN,
                            generator=generator,
                            content_hash=content_hash,
                            detail=f"Overwritten (--force) from {generator}",
                        )
                    )
                    pending_writes[rel_path] = content
                else:
                    operations.append(
                        FileOperation(
                            path=rel_path,
                            action=FileAction.SKIPPED,
                            generator=generator,
                            content_hash=content_hash,
                            detail=f"File exists; preserved without --force (origin: {generator})",
                        )
                    )

        # Step 9: Disk writing (if not dry_run)
        if not options.dry_run:
            for bak_rel, bak_content in backup_files.items():
                dest = target_dir / bak_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(bak_content, encoding="utf-8")

            for write_rel, write_content in pending_writes.items():
                dest = target_dir / write_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(write_content, encoding="utf-8")

        # Step 10: Manifest & Config generation
        now_iso = datetime.now(UTC).isoformat()
        manifest_records: dict[str, ManifestFileRecord] = {}
        for op in operations:
            if op.action != FileAction.BACKED_UP:
                manifest_records[str(op.path)] = ManifestFileRecord(
                    path=str(op.path),
                    sha256=op.content_hash,
                    generator=op.generator,
                )

        manifest = SyncManifest(
            manifest_version="1.0.0",
            project_name=project_name,
            created_at=now_iso,
            last_synced_at=now_iso,
            active_profiles=profiles,
            active_agents=agents,
            files=manifest_records,
        )

        manifest_path = target_dir / ".ai" / "sync-manifest.json"
        config_path = target_dir / ".ai" / "config.yaml"

        if not options.dry_run:
            ai_dir = target_dir / ".ai"
            ai_dir.mkdir(parents=True, exist_ok=True)

            manifest_path.write_text(
                manifest.model_dump_json(indent=2) + "\n",
                encoding="utf-8",
            )

            config_data = {
                "project_name": project_name,
                "profiles": profiles,
                "agents": agents,
                "tools": composite.required_tools,
            }
            config_path.write_text(
                yaml.safe_dump(config_data, sort_keys=False),
                encoding="utf-8",
            )

        # Step 11: Return InitializationReport
        created = sum(1 for o in operations if o.action == FileAction.CREATED)
        skipped = sum(1 for o in operations if o.action == FileAction.SKIPPED)
        backed_up = sum(1 for o in operations if o.action == FileAction.BACKED_UP)

        return InitializationReport(
            project_name=project_name,
            target_dir=target_dir,
            dry_run=options.dry_run,
            profiles=profiles,
            agents=agents,
            operations=operations,
            created_count=created,
            skipped_count=skipped,
            backed_up_count=backed_up,
            manifest_path=manifest_path if not options.dry_run else None,
            config_path=config_path if not options.dry_run else None,
        )
