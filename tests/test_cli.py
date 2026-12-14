import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from prguard.cli import main


class TestCLI(unittest.TestCase):
    def test_cli_analyze_diff_file_and_fail_on(self) -> None:
        diff_content = (
            "diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml\n"
            "--- a/.github/workflows/ci.yml\n"
            "+++ b/.github/workflows/ci.yml\n"
            "@@ -1 +1,2 @@\n"
            "+on: push\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            diff_path = Path(tmp) / "test.diff"
            diff_path.write_text(diff_content, encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(
                    [
                        "analyze",
                        "--diff-file",
                        str(diff_path),
                        "--format",
                        "json",
                        "--fail-on",
                        "high",
                    ]
                )
            self.assertEqual(code, 1)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["risk_level"], "high")

    def test_cli_audit_self(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["audit", str(repo_root), "--strict", "--format", "json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["summary"]["failures"], 0)


if __name__ == "__main__":
    unittest.main()
