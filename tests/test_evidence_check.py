"""Synthetic checks; no manuscript, private material, or external code."""

import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

module = Path(__file__).resolve().parents[1] / "scripts" / "evidence_check.py"
spec = importlib.util.spec_from_file_location("evidence_check", module)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class EvidenceChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = self.root / "values.csv"
        self.data.write_text("amount,group\n2,a\n4,a\n6,b\n", encoding="utf-8")
        self.manifest = self.root / "manifest.json"
        self.m = {
            "schema": "evidence-v1",
            "files": [{"id": "D1", "kind": "data", "path": "values.csv",
                       "sha256": hashlib.sha256(self.data.read_bytes()).hexdigest()}],
            "claims": [{"id": "C1", "verification": "numeric",
                        "evidence": [{"file": "D1", "locator": "amount, rows 2–4"}]}],
            "checks": [{"claim": "C1", "file": "D1", "column": "amount",
                        "op": "mean", "expected": "4", "tolerance": "0"}],
        }

    def check(self):
        self.manifest.write_text(json.dumps(self.m), encoding="utf-8")
        return checker.check(self.manifest)

    def test_positive_whitelist(self):
        for op, expected in (("count", "3"), ("sum", "12"), ("mean", "4"), ("min", "2"), ("max", "6")):
            with self.subTest(op=op):
                self.m["checks"][0].update(op=op, expected=expected)
                self.assertEqual(self.check()["numeric_claims"], 1)

    def test_tamper(self):
        self.data.write_text("amount\n2\n")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self.check()

    def test_wrong_result(self):
        self.m["checks"][0]["expected"] = "2"
        with self.assertRaisesRegex(ValueError, "recomputed value differs"):
            self.check()

    def test_orphan_locator(self):
        self.m["claims"][0]["evidence"][0]["file"] = "D2"
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            self.check()

    def test_path_escape(self):
        self.m["files"][0]["path"] = "../values.csv"
        with self.assertRaisesRegex(ValueError, "path escapes"):
            self.check()

    def test_manual_and_no_false_release(self):
        self.m["checks"] = []
        self.m["claims"][0]["verification"] = "manual"
        self.assertEqual(self.check()["manual_only_claims"], 1)
        self.m["claims"][0]["verification"] = "numeric"
        with self.assertRaisesRegex(ValueError, "no supported numeric check"):
            self.check()

    def test_unapproved_operation(self):
        self.m["checks"][0]["op"] = "exec"
        with self.assertRaisesRegex(ValueError, "not supported"):
            self.check()

    def test_numeric_missing_data(self):
        self.data.write_text("amount\n2\nNA\n", encoding="utf-8")
        self.m["files"][0]["sha256"] = hashlib.sha256(self.data.read_bytes()).hexdigest()
        with self.assertRaises(Exception) as error:
            self.check()
        self.assertIsInstance(error.exception, checker.InvalidOperation)

    def test_duplicate_label(self):
        self.m["files"].append(dict(self.m["files"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()
