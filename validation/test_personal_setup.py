import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("personal_setup", ROOT / "tools/personal_agent.py")
SETUP = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SETUP)


class PersonalSetupTests(unittest.TestCase):
    def test_personal_path_does_not_accept_org_or_escaping_symlink(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            personal = root / "codes"
            org = root / "code"
            project = personal / "demo"
            project.mkdir(parents=True)
            org.mkdir()
            bridge = personal / "linked"
            bridge.symlink_to(org)
            self.assertEqual(SETUP.personal_project(project, personal), project.resolve())
            for refused in (org, bridge):
                with self.assertRaises(ValueError):
                    SETUP.personal_project(refused, personal)

    def test_profiles_reference_live_repo_and_repeat_without_copies(self):
        with TemporaryDirectory() as tmp:
            state = Path(tmp) / "profiles"
            SETUP.prepare(state)
            SETUP.prepare(state)
            for name in ("codex/.codex", "cursor/.grok", "cursor/.cursor"):
                for workflow in ("workhorse", "checkpoint", "resume-work", "context-audit"):
                    skill = state / name / "skills" / workflow
                    self.assertTrue(skill.is_symlink())
                    self.assertEqual(skill.resolve(), SETUP.PLUGIN / "skills" / workflow)
            for name in ("codex/.codex/AGENTS.override.md", "claude/.claude/CLAUDE.md",
                         "cursor/.grok/AGENTS.md", "cursor/.cursor/rules/personal-engineering.md"):
                self.assertEqual((state / name).resolve(), SETUP.GUIDE)
            self.assertFalse((state / "claude/.claude/skills").exists())

    def test_launches_use_isolated_homes_and_cursor_data(self):
        state = Path("/profiles")
        project = Path("/codes/demo")
        inherited = {"HOME": "/shared", "CLAUDE_CONFIG_DIR": "/shared/.claude",
                     "CODEX_HOME": "/shared/.codex", "GROK_HOME": "/shared/.grok"}
        for client in SETUP.CLIENTS:
            args, env = SETUP.launch_spec(client, state, project, [], inherited)
            self.assertNotIn("/shared", str(env))
            if client == "claude":
                self.assertIn(str(SETUP.PLUGIN), args)
            if client == "cursor":
                self.assertIn("--user-data-dir", args)
                self.assertEqual(args[-1], str(project))
        self.assertEqual(inherited["HOME"], "/shared")
        with self.assertRaises(ValueError):
            SETUP.launch_spec("cursor-cli", state, project, ["--cwd=/code/org"], inherited)

    def test_local_routes_resolve_paths_and_keep_settings_separate(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"
            workspace.mkdir()
            (workspace / "link").symlink_to(root)
            route = {"roots": [str(workspace)], "unset": ["PROFILE"]}
            self.assertEqual(SETUP.route_project(workspace, route), workspace.resolve())
            with self.assertRaises(ValueError):
                SETUP.route_project(workspace / "link", route)
            inherited = {"HOME": str(root), "PROFILE": "shared"}
            args, env = SETUP.launch_spec("tool", root, workspace, [], inherited, route)
            self.assertEqual(args, ["tool"])
            self.assertEqual(env, {"HOME": str(root)})
            self.assertEqual(inherited["PROFILE"], "shared")
            with self.assertRaises(ValueError):
                SETUP.launch_spec("tool", root, workspace, ["--add-dir", str(root)], inherited, route)

    def test_copy_sync_preserves_local_edits(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "project/.agents/playbook"
            target.mkdir(parents=True)
            (target / ".playbook-sync.json").write_text("{}")
            SETUP.sync_copies(root)
            skill = target / "checkpoint/SKILL.md"
            self.assertEqual(skill.read_bytes(), (SETUP.PLUGIN / "skills/checkpoint/SKILL.md").read_bytes())
            skill.write_text("local edit")
            with self.assertRaises(ValueError):
                SETUP.sync_copies(root)
            self.assertEqual(skill.read_text(), "local edit")

    def test_never_overwrites_existing_profile_file(self):
        with TemporaryDirectory() as tmp:
            state = Path(tmp)
            notes = state / "codex/.codex/AGENTS.override.md"
            notes.parent.mkdir(parents=True)
            notes.write_text("existing settings")
            with self.assertRaises(ValueError):
                SETUP.prepare(state)
            self.assertEqual(notes.read_text(), "existing settings")

    def test_cursor_default_is_local_repeatable_and_respects_existing_rules(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".git").mkdir()
            SETUP.cursor_rule(project)
            SETUP.cursor_rule(project)
            rule = project / ".cursor/rules/personal-direct-response.mdc"
            self.assertIn("alwaysApply: true", rule.read_text())
            self.assertEqual((project / ".git/info/exclude").read_text().count(rule.name), 1)
            rule.write_text("custom")
            with self.assertRaises(ValueError):
                SETUP.cursor_rule(project)
            self.assertEqual(rule.read_text(), "custom")
