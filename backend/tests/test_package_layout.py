"""Transitional ASEF package-layout guard; a debt baseline, not a final architecture."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

# Exact Python modules tracked at MAINT-02's parent. Remove entries as debt is
# retired; new exceptions and package roots require an approved architecture.
LEGACY_ROOT_MODULES = frozenset(
    {
        "__init__.py",
        "api_schema.py",
        "archive_cursors.py",
        "archive_http.py",
        "archive_operations.py",
        "auth.py",
        "auth_http.py",
        "auth_postgres.py",
        "canonical_text.py",
        "conversation_postgres.py",
        "conversations.py",
        "event_bus.py",
        "export_openapi.py",
        "inference.py",
        "inference_fake.py",
        "inference_ollama.py",
        "message_http.py",
        "message_postgres.py",
        "message_submit.py",
        "operation_http.py",
        "operation_recovery.py",
        "profile.py",
        "provision.py",
        "run_executor.py",
        "run_http.py",
        "run_postgres.py",
        "run_snapshots.py",
        "session_guard.py",
        "standalone_http.py",
        "standalone_postgres.py",
        "standalone_runs.py",
        "wire_schema.py",
        "working_context.py",
    }
)
SOURCE_ROOT = Path(__file__).resolve().parents[1] / "src" / "mimir_backend"


def unauthorized_source_paths(root: Path) -> set[str]:
    """Return Python code/stub paths not in the frozen transitional inventory."""
    if not root.is_dir():
        raise ValueError(f"Missing source root: {root}")
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix in {".py", ".pyi"}
        and path.relative_to(root).as_posix() not in LEGACY_ROOT_MODULES
    }


class TestPackageLayout(unittest.TestCase):
    def test_actual_source_does_not_expand_legacy_layout(self) -> None:
        unexpected = unauthorized_source_paths(SOURCE_ROOT)
        self.assertFalse(
            unexpected,
            f"Unclassified source paths: {sorted(unexpected)}; "
            "use an approved package map, not new legacy exceptions.",
        )

    def test_existing_root_modules_can_be_removed(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "__init__.py").touch()
            self.assertEqual(unauthorized_source_paths(root), set())

    def test_new_root_and_unclassified_packages_are_rejected(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "another.py").touch()
            (root / "another.pyi").touch()
            (root / "unclassified").mkdir()
            (root / "unclassified" / "service.py").touch()
            self.assertEqual(
                unauthorized_source_paths(root),
                {"another.py", "another.pyi", "unclassified/service.py"},
            )
