"""Keep catalogue paths and reviewed reference outputs reproducible."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
STUDY = RESEARCH / "01-evidence-reuse"


class Research(unittest.TestCase):
    def test_catalogue(self):
        index = json.loads((RESEARCH / "index.json").read_text())
        self.assertEqual(index["version"], 1)
        seen = set()
        for study in index["studies"]:
            sid = study["id"]
            self.assertRegex(sid, r"^[0-9]+-[a-z0-9-]+$")
            self.assertNotIn(sid, seen)
            seen.add(sid)
            self.assertGreater(study["revision"], 0)
            for key in ("question", "requires", "baseline", "candidate", "measures", "limit"):
                self.assertTrue(study[key])
            self.assertIn(study["stage"], ("protocol", "synthetic", "replicated"))
            if study["stage"] == "replicated":
                self.assertTrue(study["replication"])
            for key in ("guide", "replay", "results"):
                if key != "guide" and study["stage"] == "protocol":
                    self.assertIsNone(study[key])
                    continue
                path = (RESEARCH / study[key]).resolve()
                self.assertTrue(path.is_relative_to(RESEARCH / sid) and path.is_file())
        self.assertTrue({"01-evidence-reuse", "02-handoff-context"} <= seen)

    def test_report_without_git(self):
        output = subprocess.check_output(
            [sys.executable, "-I", STUDY / "replay.py"], timeout=15
        )
        result = json.loads(output)
        self.assertNotIn("git", result)
        self.assertEqual(result["report"], self.reference()["report"])

    def reference(self):
        return json.loads((STUDY / "results.json").read_text())

    def test_reference_and_counterexamples(self):
        import hashlib

        kit = ROOT / "harness.py"
        reference = self.reference()
        if hashlib.sha256(kit.read_bytes()).hexdigest() != reference["kit_sha256"]:
            self.skipTest("Study 01 requires the historical runner pinned in its guide")
        output = subprocess.check_output(
            [sys.executable, "-I", STUDY / "replay.py", "--kit", kit], timeout=90
        )
        for family, count in (("git", 8), ("report", 7)):
            result = json.loads(output)[family]
            self.assertEqual(result, reference[family])
            self.assertEqual(len(result["cases"]), count)
            self.assertEqual(result["policies"]["scope_inputs"]["wrong_reuse"], 1)
            self.assertEqual(result["policies"]["always_rerun"]["wrong_reuse"], 0)
