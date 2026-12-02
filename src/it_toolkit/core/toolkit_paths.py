from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitPaths:
    """Centralized application and writable-data locations."""

    application_root: Path
    configuration_root: Path
    data_root: Path
    report_root: Path
    dependency_repository_root: Path
    runtime_staging_root: Path
    audit_root: Path

    def __post_init__(self):
        for name in (
            "application_root",
            "configuration_root",
            "data_root",
            "report_root",
            "dependency_repository_root",
            "runtime_staging_root",
            "audit_root",
        ):
            object.__setattr__(
                self,
                name,
                Path(getattr(self, name)).expanduser(),
            )

    @classmethod
    def from_roots(
        cls,
        application_root: Path,
        configuration_root: Path | None = None,
        data_root: Path | None = None,
        report_root: Path | None = None,
        dependency_repository_root: Path | None = None,
        runtime_staging_root: Path | None = None,
        audit_root: Path | None = None,
    ):
        application_root = Path(application_root)

        configuration_root = (
            Path(configuration_root)
            if configuration_root is not None
            else application_root / "config"
        )

        data_root = (
            Path(data_root)
            if data_root is not None
            else application_root
        )

        report_root = (
            Path(report_root)
            if report_root is not None
            else data_root / "reports"
        )

        dependency_repository_root = (
            Path(dependency_repository_root)
            if dependency_repository_root is not None
            else application_root / "dependencies/repository"
        )

        runtime_staging_root = (
            Path(runtime_staging_root)
            if runtime_staging_root is not None
            else data_root / "dependencies/staged/runtimes"
        )

        audit_root = (
            Path(audit_root)
            if audit_root is not None
            else report_root
        )

        return cls(
            application_root=application_root,
            configuration_root=configuration_root,
            data_root=data_root,
            report_root=report_root,
            dependency_repository_root=dependency_repository_root,
            runtime_staging_root=runtime_staging_root,
            audit_root=audit_root,
        )

    @property
    def toolkit_config(self) -> Path:
        return self.configuration_root / "toolkit.json"

    @property
    def runtime_history(self) -> Path:
        return self.audit_root / "runtime_history.jsonl"

    def ensure_writable_directories(self):
        """Create only directories intended to contain generated data."""

        for directory in (
            self.report_root,
            self.runtime_staging_root,
            self.audit_root,
        ):
            directory.mkdir(
                parents=True,
                exist_ok=True,
            )
