import json
from pathlib import Path
import plistlib
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import install_discovery as discovery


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
