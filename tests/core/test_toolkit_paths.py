import tempfile
import unittest
from pathlib import Path

from it_toolkit.core.toolkit_paths import ToolkitPaths


class ToolkitPathsTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_default_paths_preserve_standalone_layout(self):
        paths = ToolkitPaths.from_roots(
            application_root=self.root,
        )

        self.assertEqual(
            paths.configuration_root,
            self.root / "config",
        )

        self.assertEqual(
            paths.report_root,
            self.root / "reports",
        )

        self.assertEqual(
            paths.dependency_repository_root,
            self.root / "dependencies" / "repository",
        )

        self.assertEqual(
            paths.runtime_staging_root,
            self.root / "dependencies" / "staged" / "runtimes",
        )

        self.assertEqual(
            paths.audit_root,
            paths.report_root,
        )

    def test_external_paths_are_respected(self):
        shared = self.root / "shared"

        paths = ToolkitPaths.from_roots(
            application_root=self.root / "application",
            configuration_root=shared / "configuration",
            data_root=shared / "data",
            report_root=shared / "reports",
            dependency_repository_root=shared / "packages",
            runtime_staging_root=shared / "runtimes",
            audit_root=shared / "audit",
        )

        self.assertEqual(
            paths.configuration_root,
            shared / "configuration",
        )

        self.assertEqual(
            paths.report_root,
            shared / "reports",
        )

        self.assertEqual(
            paths.runtime_staging_root,
            shared / "runtimes",
        )

        self.assertEqual(
            paths.audit_root,
            shared / "audit",
        )

    def test_toolkit_config_path(self):
        paths = ToolkitPaths.from_roots(
            application_root=self.root,
        )

        self.assertEqual(
            paths.toolkit_config,
            self.root / "config" / "toolkit.json",
        )

    def test_runtime_history_path(self):
        paths = ToolkitPaths.from_roots(
            application_root=self.root,
        )

        self.assertEqual(
            paths.runtime_history,
            self.root / "reports" / "runtime_history.jsonl",
        )

    def test_writable_directories_are_created(self):
        paths = ToolkitPaths.from_roots(
            application_root=self.root / "application",
            data_root=self.root / "shared",
        )

        paths.ensure_writable_directories()

        self.assertTrue(paths.report_root.is_dir())
        self.assertTrue(paths.runtime_staging_root.is_dir())
        self.assertTrue(paths.audit_root.is_dir())

    def test_application_directory_is_not_created(self):
        application = self.root / "application"
        data = self.root / "external_data"

        paths = ToolkitPaths.from_roots(
            application_root=application,
            data_root=data,
        )

        paths.ensure_writable_directories()

        self.assertFalse(application.exists())

        self.assertTrue(paths.report_root.is_dir())
        self.assertTrue(paths.runtime_staging_root.is_dir())
        self.assertTrue(paths.audit_root.is_dir())


if __name__ == "__main__":
    unittest.main()
