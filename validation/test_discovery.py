import base64
import json
from pathlib import Path
import plistlib
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import install_discovery as discovery, personal_agent


class DiscoveryTests(unittest.TestCase):
    def test_scan_is_repeatable_and_keeps_files_local(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "project with spaces"
            project.mkdir()
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            command = [sys.executable, "-I", str(discovery.SCRIPT), str(root), "--once"]
            for _ in range(2):
                subprocess.run(command, check=True)
            agents = project / ".agents"
            for source in discovery.SOURCE.iterdir():
                if (source / "SKILL.md").is_file():
                    self.assertEqual((agents / "skills" / source.name).resolve(), source)
                    self.assertEqual((agents / "playbook" / source.name / "SKILL.md").read_bytes(),
                                     (source / "SKILL.md").read_bytes())
            self.assertTrue(json.loads((agents / "playbook/.playbook-sync.json").read_text()))
            status = subprocess.check_output(["git", "status", "--porcelain"], cwd=project)
            self.assertEqual(status, b"")

    def test_skips_links_and_custom_manifests(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = root / ".outside"
            outside.mkdir()
            (root / "link").symlink_to(outside)
            manifest = root / "custom/.agents/skills.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text("{}")
            discovery.scan(root)
            self.assertFalse((outside / ".agents").exists())
            self.assertEqual(manifest.read_text(), "{}")
            self.assertFalse((manifest.parent / "skills").exists())

    def test_installs_once_and_preserves_an_existing_agent(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(Path, "home", return_value=root), patch.object(sys, "platform", "darwin"), \
                    patch.object(subprocess, "run") as run:
                run.return_value.returncode = 0
                discovery.install(root)
                discovery.install(root)
                plist = root / "Library/LaunchAgents" / (discovery.LABEL + ".plist")
                settings = plistlib.loads(plist.read_bytes())
                self.assertEqual(settings["WatchPaths"], [str(root)])
                self.assertEqual(settings["ProgramArguments"][-2:], [str(root), "--once"])
                self.assertEqual([call.args[0][1] for call in run.call_args_list], ["bootstrap", "print"])
                with self.assertRaises(ValueError):
                    discovery.install(root / "different")

    def test_linux_timer_escapes_paths_and_preserves_conflicts(self):
        with TemporaryDirectory() as tmp, patch.dict("os.environ", XDG_CONFIG_HOME=tmp), \
                patch.object(subprocess, "run") as run:
            workspace = Path(tmp) / "projects %i $HOME"
            discovery.install_linux(workspace)
            directory = Path(tmp) / "systemd/user"
            service = directory / (discovery.LABEL + ".service")
            self.assertIn('projects %%i $$HOME"', service.read_text())
            self.assertIn("OnUnitInactiveSec=60s", (directory / (discovery.LABEL + ".timer")).read_text())
            self.assertEqual(run.call_args.args[0], ["systemctl", "--user", "enable", "--now",
                                                    discovery.LABEL + ".timer"])
            with self.assertRaises(ValueError):
                discovery.install_linux(Path(tmp) / "another")

    def test_windows_task_quotes_workspace_and_uses_current_user(self):
        with patch.object(subprocess, "run") as run:
            discovery.install_windows(Path(r"C:\User's Projects"))
            command = run.call_args.args[0]
            script = base64.b64decode(command[-1]).decode("utf-16le")
            self.assertIn(r""" "C:\User''s Projects" """.strip(), script)
            self.assertIn("-LogonType Interactive -RunLevel Limited", script)
            self.assertIn("-RepetitionInterval (New-TimeSpan -Minutes 1)", script)
            self.assertIn("Register-ScheduledTask", script)

    def test_windows_copies_without_link_permission(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            project = root / "demo"
            project.mkdir()
            error = PermissionError("Link unavailable")
            error.winerror = 1314
            with patch.object(sys, "platform", "win32"), patch.object(Path, "symlink_to", side_effect=error):
                discovery.scan(root)
                discovery.scan(root)
            skills = project / ".agents/skills"
            self.assertTrue((skills / ".playbook-sync.json").is_file())
            self.assertFalse((skills / "checkpoint").is_symlink())
            self.assertFalse((skills / "playbook-checkpoint").exists())
            file = skills / "checkpoint/SKILL.md"
            file.unlink()
            personal_agent.sync_copies(root)
            self.assertTrue(file.is_file())
            file.write_text("local change")
            with self.assertRaises(ValueError):
                personal_agent.sync_copies(root)
            self.assertEqual(file.read_text(), "local change")
