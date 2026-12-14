import json
import unittest

from prguard.analyzer import analyze_diff
from prguard.formatter import format_analysis_json, format_analysis_markdown

CLEAN_DIFF = """diff --git a/src/app.py b/src/app.py
index 1111111..2222222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,3 @@
 def greet():
-    return "hi"
+    return "hello"
diff --git a/tests/test_app.py b/tests/test_app.py
index 1111111..2222222 100644
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -1,2 +1,3 @@
 def test_greet():
-    assert True
+    assert greet() == "hello"
"""

SECRET_DIFF = """diff --git a/src/config.py b/src/config.py
index 1111111..2222222 100644
--- a/src/config.py
+++ b/src/config.py
@@ -1 +1,2 @@
+API_KEY = "sk-abcdefghijklmnopqrstuvwxyz123456"
"""

WORKFLOW_DIFF = """diff --git a/.github/workflows/release.yml b/.github/workflows/release.yml
index 1111111..2222222 100644
--- a/.github/workflows/release.yml
+++ b/.github/workflows/release.yml
@@ -1 +1,2 @@
+name: Release
"""


class TestAnalyzer(unittest.TestCase):
    def test_clean_diff_with_tests_is_low_risk(self) -> None:
        report = analyze_diff(CLEAN_DIFF)
        self.assertEqual(report.files_changed, 2)
        self.assertEqual(report.risk_level, "low")
        self.assertEqual(report.findings, [])

    def test_secret_detection_triggers_critical(self) -> None:
        report = analyze_diff(SECRET_DIFF)
        self.assertEqual(report.risk_level, "critical")
        categories = {f.category for f in report.findings}
        self.assertIn("secret-exposure", categories)
        self.assertIn("missing-tests", categories)

    def test_workflow_change_triggers_high(self) -> None:
        report = analyze_diff(WORKFLOW_DIFF)
        self.assertEqual(report.risk_level, "high")
        self.assertEqual(report.findings[0].category, "sensitive-path")

    def test_formatters_output_valid_json_and_markdown(self) -> None:
        report = analyze_diff(WORKFLOW_DIFF)
        parsed = json.loads(format_analysis_json(report))
        self.assertEqual(parsed["risk_level"], "high")
        md = format_analysis_markdown(report)
        self.assertIn("## prguard PR Risk Report", md)
        self.assertIn("sensitive-path", md)


if __name__ == "__main__":
    unittest.main()
