import unittest

from sdlc_agent.commit import validate_commit_message
from sdlc_agent.diff_parser import parse_diff
from sdlc_agent.report import render_pr_description, render_report
from sdlc_agent.rules import analyze

SAMPLE_DIFF = """diff --git a/src/auth/login.py b/src/auth/login.py
--- a/src/auth/login.py
+++ b/src/auth/login.py
@@ -1,3 +1,5 @@
 import os
+API_KEY = "sk-live-1234567890"
+# TODO: rotate this
 def login(user):
-    return False
+    return True
diff --git a/test/test_login.py b/test/test_login.py
--- a/test/test_login.py
+++ b/test/test_login.py
@@ -1,2 +1,3 @@
 def test_login():
+    assert login("aamer")
     pass
"""

CLEAN_DIFF = """diff --git a/src/util.py b/src/util.py
--- a/src/util.py
+++ b/src/util.py
@@ -1,2 +1,2 @@
 def add(a, b):
-    return a - b
+    return a + b
diff --git a/test/test_util.py b/test/test_util.py
--- a/test/test_util.py
+++ b/test/test_util.py
@@ -1,2 +1,3 @@
 def test_add():
+    assert add(1, 2) == 3
     pass
"""


class TestDiffParser(unittest.TestCase):
    def test_parses_files_and_counts(self):
        changes = parse_diff(SAMPLE_DIFF)
        self.assertEqual(len(changes), 2)
        self.assertEqual(changes[0].path, "src/auth/login.py")
        self.assertEqual(changes[0].additions, 3)
        self.assertEqual(changes[0].deletions, 1)
        self.assertTrue(changes[1].is_test)


class TestRules(unittest.TestCase):
    def test_sensitive_path_and_secret_are_high_risk(self):
        analysis = analyze(parse_diff(SAMPLE_DIFF))
        messages = " ".join(f.message for f in analysis.findings)
        self.assertIn("Sensitive path", messages)
        self.assertIn("hard-coded secret", messages)
        self.assertEqual(analysis.risk_level, "HIGH")

    def test_clean_change_is_low_risk(self):
        analysis = analyze(parse_diff(CLEAN_DIFF))
        self.assertEqual(analysis.findings, [])
        self.assertEqual(analysis.risk_level, "LOW")

    def test_missing_tests_flagged(self):
        diff = CLEAN_DIFF.split("diff --git a/test")[0]
        analysis = analyze(parse_diff(diff))
        self.assertTrue(any("No test files" in f.message for f in analysis.findings))


class TestCommit(unittest.TestCase):
    def test_valid_messages(self):
        for msg in ["feat: add risk scoring", "fix(api): handle empty diff", "chore!: drop python 3.9"]:
            ok, _ = validate_commit_message(msg)
            self.assertTrue(ok, msg)

    def test_invalid_messages(self):
        for msg in ["added stuff", "Feat: capital", "feat add colon"]:
            ok, _ = validate_commit_message(msg)
            self.assertFalse(ok, msg)


class TestReport(unittest.TestCase):
    def test_report_and_pr_description(self):
        analysis = analyze(parse_diff(SAMPLE_DIFF))
        self.assertIn("Risk: HIGH", render_report(analysis))
        pr = render_pr_description(analysis, title="Harden login")
        self.assertIn("## Harden login", pr)
        self.assertIn("Test plan", pr)


if __name__ == "__main__":
    unittest.main()
