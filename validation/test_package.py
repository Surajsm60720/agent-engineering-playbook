import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/personal-engineering"
PACKS = json.loads((ROOT / "packs.json").read_text())
SKILLS = PLUGIN / "skills"


def setup(project, *args):
    return subprocess.run(
        [sys.executable, str(ROOT / "tools/setup_project.py"), str(project), *args],
        capture_output=True, text=True, check=False,
    )


class PackageTests(unittest.TestCase):
    def test_packs_cover_skills_once_and_references_resolve(self):
        names = [name for pack in PACKS.values() for name in pack]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(set(names), {p.parent.name for p in SKILLS.glob("*/SKILL.md")})
        for name in names:
            with self.subTest(name=name):
                self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertLessEqual(len(name), 64)
                skill = SKILLS / name / "SKILL.md"
                header = skill.read_text().split("---", 2)[1].strip().splitlines()
                self.assertEqual(header[0], f"name: {name}")
                description = header[1].removeprefix("description: ")
                self.assertNotEqual(description, header[1])
                self.assertTrue(1 <= len(description) <= 1024)
                for path in re.findall(r"\]\((references/[^)]+)\)", skill.read_text()):
                    self.assertTrue((skill.parent / path).is_file(), path)

    def test_manifests_reference_the_same_plugin(self):
        for path in ["plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"]:
            with self.subTest(path=path):
                doc = json.loads((PLUGIN / path).read_text())
                self.assertEqual(doc["name"], PLUGIN.name)
                self.assertEqual(doc["version"], "1.1.0")
                for key in ("skills", "agents"):
                    if key in doc:
                        self.assertTrue((PLUGIN / doc[key]).is_dir())
        for path in [".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"]:
            with self.subTest(path=path):
                item, = json.loads((ROOT / path).read_text())["plugins"]
                source = item["source"]
                if isinstance(source, dict):
                    source = source["path"]
                self.assertEqual(item["name"], PLUGIN.name)
                self.assertEqual((ROOT / source).resolve(), PLUGIN)

    def test_role_adapters_match(self):
        subprocess.run([sys.executable, str(ROOT / "tools/sync_roles.py")], check=True)

    def test_preview_apply_reapply_for_multiple_hosts(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            args = ("--host", "codex", "--host", "claude", "--host", "cursor", "--host", "generic",
                    "--pack", "all", "--instructions", "--wiki")
            preview = setup(project, *args)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(list(project.iterdir()), [])
            apply = setup(project, *args, "--apply")
            self.assertEqual(apply.returncode, 0, apply.stderr)
            for path in (".agents/skills", ".claude/skills", ".engineering/skills"):
                self.assertEqual(len(list((project / path).glob("*/SKILL.md"))), sum(map(len, PACKS.values())))
            self.assertTrue((project / ".codex/agents/regression-tester.toml").is_file())
            self.assertTrue((project / ".cursor/agents/ui-ux-reviewer.md").is_file())
            self.assertEqual((project / "CLAUDE.md").read_text().strip(), "@AGENTS.md")
            self.assertTrue((project / "docs/project-wiki/index.md").is_file())
            self.assertIn("Created 0 files", setup(project, *args, "--apply").stdout)

    def test_core_retains_project_instructions_without_visual_bloat(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            (project / "AGENTS.md").write_text("Project instructions")
            result = setup(project, "--host", "codex", "--instructions", "--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((project / "AGENTS.md").read_text(), "Project instructions")
            self.assertIn("preserve AGENTS.md", result.stdout)
            self.assertTrue((project / ".agents/skills/verify-app-workflows").is_dir())
            self.assertFalse((project / ".agents/skills/swift-engineering").exists())
            self.assertFalse((project / ".codex/agents/ui-ux-reviewer.toml").exists())
            self.assertFalse((project / ".codex/agents/workhorse-judge.toml").exists())
            self.assertFalse((project / ".agents/skills/workhorse").exists())

    def test_workhorse_pack_installs_helper_and_judge_for_each_host(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            result = setup(project, "--host", "codex", "--host", "claude", "--host", "cursor",
                           "--host", "generic", "--pack", "workhorse", "--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            for base in (".agents", ".claude", ".engineering"):
                skill = project / base / "skills/workhorse"
                self.assertTrue((skill / "WORKHORSE.md").is_file())
                self.assertTrue((skill / "scripts/review.py").is_file())
            for base, suffix in ((".codex", ".toml"), (".claude", ".md"), (".cursor", ".md"),
                                 (".engineering", ".md")):
                self.assertTrue((project / base / "agents" / f"workhorse-judge{suffix}").is_file())
            self.assertFalse((project / ".agents/skills/swift-engineering").exists())

    def test_interface_pack_installs_standalone_design_workflows(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            result = setup(project, "--host", "codex", "--pack", "interface", "--apply")
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("impeccable", "unslop-anything", "design-taste-frontend"):
                self.assertTrue((project / ".agents/skills" / name / "SKILL.md").is_file())

    def test_conflict_leaves_all_other_paths_unwritten(self):
        with TemporaryDirectory() as temp:
            project = Path(temp)
            skill = project / ".agents/skills/review-change-impact/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("Existing user work")
            result = setup(project, "--host", "codex", "--apply")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("conflict", result.stderr)
            self.assertEqual(skill.read_text(), "Existing user work")
            self.assertFalse((project / ".codex").exists())
            self.assertEqual(list(skill.parent.parent.iterdir()), [skill.parent])

    def test_symlink_does_not_write_outside_project(self):
        with TemporaryDirectory() as temp, TemporaryDirectory() as external:
            project = Path(temp)
            (project / ".agents").symlink_to(external, target_is_directory=True)
            result = setup(project, "--host", "codex", "--apply")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("symbolic link", result.stderr)
            self.assertEqual(list(Path(external).iterdir()), [])
