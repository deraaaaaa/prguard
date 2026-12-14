import tempfile
import unittest
from pathlib import Path

from prguard.auditor import audit_repository


class TestAuditor(unittest.TestCase):
    def test_empty_dir_fails_required_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            report = audit_repository(Path(tmp))
            self.assertGreater(report.failures, 0)

    def test_complete_repo_passes_all_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "LICENSE").write_text("MIT", encoding="utf-8")
            (root / "README.md").write_text("# Demo", encoding="utf-8")
            (root / "CONTRIBUTING.md").write_text("# Contrib", encoding="utf-8")
            (root / "SECURITY.md").write_text("# Sec", encoding="utf-8")
            (root / "CHANGELOG.md").write_text("# Log", encoding="utf-8")
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yml").write_text(
                "name: CI", encoding="utf-8"
            )
            (root / "tests").mkdir()

            report = audit_repository(root)
            self.assertEqual(report.failures, 0)
            self.assertEqual(report.warnings, 0)
            self.assertEqual(report.passed, 7)


if __name__ == "__main__":
    unittest.main()
