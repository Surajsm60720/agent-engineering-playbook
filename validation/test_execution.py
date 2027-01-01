import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("launcher", ROOT / "tools/personal_agent.py")
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        self.policy = {"children": {"code-reviewer": "fixture-worker"}, "host": "antigravity-cli", "selector": "fixture-orchestrator",
                       "planner": "fixture-planner", "executor": "fixture-worker",
                       "limits": {"concurrentChildren": 2, "totalChildStarts": 5,
                                  "reservedReviewStarts": 2, "retriesPerTask": 1}}

    def test_pair(self):
        args = launcher.execution_args(self.policy, "orchestrator", ["-p", "test"])
        self.assertEqual(args[1], "fixture-orchestrator")
        self.assertEqual(json.loads(args[3])["orchestrator"]["executor"], "fixture-worker")
        self.assertIn("reservedReviewStarts", args[-1])

    def test_explicit_reviewer(self):
        args = launcher.execution_args(self.policy, "code-reviewer", ["-p", "test"])
        self.assertEqual(args[2], "fixture-worker")
        self.assertNotIn("--settings", args)
        self.assertIn("Keep application code unchanged", args[-1])

    def test_override_and_fallback_blocked(self):
        for args in (["--model", "x"], ["-p", "test", "--settings", "{}"], []):
            with self.assertRaises(ValueError):
                launcher.execution_args(self.policy, "orchestrator", args)
        for field in ("executor", "selector", "planner"):
            with self.assertRaises(ValueError):
                launcher.execution_args({**self.policy, field: "inherit"}, "orchestrator", ["-p", "x"])

    def test_missing_child_does_not_inherit(self):
        with self.assertRaises(ValueError):
            launcher.execution_args(self.policy, "workhorse-judge", ["-p", "grade"])

    def test_launcher_entry_point(self):
        from unittest.mock import patch
        with TemporaryDirectory() as home:
            policy = Path(home) / "plan.json"
            policy.write_text(json.dumps(self.policy))
            args = ["personal-agent", "agy", "--project", str(ROOT), "--execution", str(policy),
                    "--role", "code-reviewer", "--", "-p", "Review a synthetic diff"]
            with patch.object(launcher.sys, "argv", args), patch.object(Path, "home", return_value=Path(home)), \
                    patch.object(launcher.shutil, "which", return_value="agy"), \
                    patch.object(launcher.os, "chdir"), patch.object(launcher.os, "execve") as invoke:
                launcher.main()
                self.assertEqual(invoke.call_args.args[1][:4], ["agy", "--no-server", "--model", "fixture-worker"])

    def test_scoped_role_copies(self):
        spec = importlib.util.spec_from_file_location("roles", ROOT / "tools/sync_roles.py")
        roles = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(roles)
        with TemporaryDirectory() as tmp:
            for host, fields in [("codex-local", {"model_reasoning_effort": "fixture-effort"}),
                                 ("opencode", {"mode": "subagent", "variant": "fixture-effort"}),
                                 ("claude-code", {"effort": "fixture-effort"})]:
                out = Path(tmp) / host
                agents = {name: {"model": "fixture", **fields} for name in json.loads(roles.SOURCE.read_text())}
                plan = {"host": host, "agents": agents}
                roles.scoped_roles(plan, out)
                self.assertEqual(len(list(out.iterdir())), 6)
                for entry in out.iterdir():
                    self.assertIn("fixture", entry.read_text())
                    self.assertIn("Follow the assigned scope", entry.read_text())
                with self.assertRaises(FileExistsError):
                    roles.scoped_roles(plan, out)

    def test_explicit_ten_child_policy(self):
        self.policy["limits"].update(concurrentChildren=10, totalChildStarts=15, reservedReviewStarts=5)
        launcher.execution_args(self.policy, "orchestrator", ["-p", "test"])
        self.policy["limits"]["concurrentChildren"] = 11
        with self.assertRaises(ValueError):
            launcher.execution_args(self.policy, "orchestrator", ["-p", "test"])
