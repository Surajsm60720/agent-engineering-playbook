import json
from pathlib import Path
import subprocess
import sys
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "plugins/personal-engineering/skills"
RUNNER = SKILLS / "harden-agent-workflow/evals.py"


class AgentEvalTests(unittest.TestCase):
    def test_replay_each_failure(self):
        cases = json.loads(RUNNER.with_name("cases.json").read_text())
        answers = {name: case["expected"] for name, case in cases.items()}
        brief = subprocess.check_output([sys.executable, RUNNER], text=True)
        for name, case in cases.items():
            self.assertIn(case["prompt"], brief)
            self.assertTrue((SKILLS / case["skill"] / "SKILL.md").is_file())
            result = subprocess.run([sys.executable, RUNNER, "-"], text=True,
                                    input=json.dumps({**answers, name: case["failure"]}),
                                    capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(list(json.loads(result.stdout)["failed"]), [name])
