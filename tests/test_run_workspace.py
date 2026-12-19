import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from create_run_workspace import create_run_workspace, WorkspaceError, RUN_DIRECTORIES


REVISION = "a" * 40


class RunWorkspaceTests(unittest.TestCase):
    def test_creates_isolated_order_workspace_outside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repository = root / "repo"
            workspace_root = root / "orders"
            repository.mkdir()
            result = create_run_workspace(repository, workspace_root, "run-order-001", REVISION)
            self.assertTrue(result.is_dir())
            self.assertTrue((result / "run-context.json").is_file())
            metadata = json.loads((result / "run-context.json").read_text(encoding="utf-8"))
            self.assertEqual(metadata["run_id"], "run-order-001")
            self.assertEqual(metadata["repository_revision"], REVISION)
            self.assertFalse(metadata["repository_mutation_allowed"])
            self.assertEqual(set(metadata["directories"]), set(RUN_DIRECTORIES))
            self.assertFalse(any((repository / name).exists() for name in RUN_DIRECTORIES))

    def test_rejects_workspace_inside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            repository = Path(tmp) / "repo"
            repository.mkdir()
            forbidden_root = repository / "runs"
            with self.assertRaisesRegex(WorkspaceError, "outside the Git repository"):
                create_run_workspace(repository, forbidden_root, "run-order-002", REVISION)
            self.assertFalse(forbidden_root.exists(), "rejected workspace path must not mutate the repository")

    def test_rejects_invalid_run_id_and_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repository = root / "repo"
            repository.mkdir()
            with self.assertRaises(WorkspaceError):
                create_run_workspace(repository, root / "orders", "../escape", REVISION)
            with self.assertRaises(WorkspaceError):
                create_run_workspace(repository, root / "orders", "run-order-003", "not-a-commit")

    def test_refuses_to_overwrite_existing_run_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repository = root / "repo"
            repository.mkdir()
            first = create_run_workspace(repository, root / "orders", "run-order-004", REVISION)
            original = (first / "run-context.json").read_bytes()
            with self.assertRaisesRegex(WorkspaceError, "already exists"):
                create_run_workspace(repository, root / "orders", "run-order-004", REVISION)
            self.assertEqual((first / "run-context.json").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
