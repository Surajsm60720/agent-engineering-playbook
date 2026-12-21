import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1] / "plugins/personal-engineering/skills/workhorse"
HELPER = ROOT / "scripts/review.py"
EXAMPLE = ROOT / "examples/run.json"


class ManualReviewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.scratch = Path(temp.name)
        self.run = self.scratch / "run.json"
        self.run.write_bytes(EXAMPLE.read_bytes())
        self.page = self.scratch / "packet.html"
        self.export = self.scratch / "review.json"
        self.log = self.scratch / "feedback.json"
        result = self.command("render", self.run, self.page)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = re.search(r'<script type="application/json" id="run-data">(.*?)</script>', self.page.read_text())
        self.payload = json.loads(data.group(1))
        self.review = {key: self.payload[key] for key in ("run_id", "revision", "packet_id")}
        self.review["results"] = [
            {"id": case["id"], "reviewed": True, "outcome": "pass", "notes": ""}
            for case in self.payload["cases"]
        ]

    def command(self, *args):
        return subprocess.run([sys.executable, str(HELPER), *map(str, args)], capture_output=True, text=True)

    def feedback(self):
        self.export.write_text(json.dumps(self.review))
        return self.command("feedback", self.run, self.export, self.log)

    def test_judge_and_manual_gate_are_separate(self):
        result = self.feedback()
        self.assertEqual(result.returncode, 0, result.stderr)
        log = json.loads(self.log.read_text())
        self.assertEqual(log["manual_gate"], "pass")
        self.assertEqual(log["judge_verdict"], "blocked")
        self.assertEqual(log["packet_id"], self.payload["packet_id"])

    def test_failed_case_and_pending_case_keep_feedback(self):
        self.review["results"][0].update(outcome="failed", notes="The value reset.")
        self.review["results"][1].update(outcome="pending", reviewed=False)
        self.assertEqual(self.feedback().returncode, 0)
        log = json.loads(self.log.read_text())
        self.assertEqual(log["manual_gate"], "changes-required")
        self.assertEqual(log["non_pass_cases"][0]["notes"], "The value reset.")
        self.assertEqual(log["non_pass_cases"][1]["outcome"], "pending")

    def test_rejects_changed_steps_on_same_candidate(self):
        manifest = json.loads(self.run.read_text())
        manifest["cases"][0]["steps"].append("Reopen the application.")
        self.run.write_text(json.dumps(manifest))
        result = self.feedback()
        self.assertEqual(result.returncode, 1)
        self.assertIn("packet does not match", result.stderr)
        self.assertFalse(self.log.exists())

    def test_rejects_incomplete_or_stale_export(self):
        self.review["results"].pop()
        self.assertIn("missing review case", self.feedback().stderr)
        self.review["revision"] = "another-revision"
        self.assertIn("does not match the run", self.feedback().stderr)
        self.assertFalse(self.log.exists())

    def test_outputs_are_not_overwritten(self):
        existing = self.page.read_bytes()
        self.assertEqual(self.command("render", self.run, self.page).returncode, 1)
        self.assertEqual(self.page.read_bytes(), existing)

    def test_failure_without_explanation_is_rejected(self):
        self.review["results"][0]["outcome"] = "failed"
        self.assertIn("requires notes", self.feedback().stderr)
        self.assertFalse(self.log.exists())
