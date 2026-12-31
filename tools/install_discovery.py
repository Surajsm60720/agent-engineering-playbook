#!/usr/bin/env python3
"""Enable automatic skill discovery for one workspace on macOS."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys

SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parents[1]
SOURCE = REPO / "plugins/personal-engineering/skills"
LABEL = "local.playbook.discovery"
MANIFEST = {"entries": [{"path": ".agents/playbook"}]}


def provision(project, sources):
    agents = project / ".agents"
    skills = agents / "skills"
    copies = agents / "playbook"
    marker = copies / ".playbook-sync.json"
    manifest = agents / "skills.json"
    git = project / ".git"
    exclude = git / "info/exclude"
    if any(p.is_symlink() for p in (agents, skills, copies, marker, manifest, git,
                                    exclude.parent, exclude)):
        return
    if (project / ".claude/skills").resolve() == skills:
        return
    if git.is_file() or (git.is_dir() and not exclude.is_file()):
        return
    if manifest.exists():
        if not marker.is_file():
            return
        if json.loads(manifest.read_text()).get("entries") != MANIFEST["entries"]:
            return
    elif copies.exists():
        return

    links = {}
    for src in sources:
        target = skills / src.name
        if (target.exists() or target.is_symlink()) and target.resolve() != src:
            target = skills / ("playbook-" + src.name)
        if (target.exists() or target.is_symlink()) and target.resolve() != src:
            raise ValueError(f"Conflicting skill: {target}")
        links[target] = src

    if git.is_dir():
        patterns = ["/.agents/skills.json", "/.agents/playbook/"]
        patterns.extend("/" + str(t.relative_to(project)) for t in links)
        existing = set(exclude.read_text().splitlines())
        missing = [p for p in patterns if p not in existing]
        if missing:
            with exclude.open("a") as f:
                f.write("\n# Local playbook\n" + "\n".join(missing) + "\n")

    if not manifest.exists():
        agents.mkdir(exist_ok=True)
        other = sorted(p.name for p in skills.glob("*") if (p / "SKILL.md").is_file()
                       and p.name not in {s.name for s in sources})
        for src in sources:
            shutil.copytree(src, copies / src.name, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        hashes = {str(f.relative_to(copies)): hashlib.sha256(f.read_bytes()).hexdigest()
                  for f in copies.rglob("*") if f.is_file()}
        marker.write_text(json.dumps(hashes, indent=2) + "\n")
        with manifest.open("x") as f:
            json.dump({**MANIFEST, "exclude": other}, f, indent=2)
            f.write("\n")
    skills.mkdir(exist_ok=True)
    for target, src in links.items():
        if not target.is_symlink():
            target.symlink_to(src, target_is_directory=True)


def scan(root):
    sources = sorted(p for p in SOURCE.iterdir() if (p / "SKILL.md").is_file())
    if not sources:
        raise ValueError("No skills found in the checkout")
    for project in root.iterdir():
        if project.name.startswith(".") or project.is_symlink() or not project.is_dir() or project == REPO:
            continue
        try:
            provision(project, sources)
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)


def install(root):
    if sys.platform != "darwin":
        raise ValueError("Automatic discovery requires macOS")
    directory = Path.home() / "Library/LaunchAgents"
    directory.mkdir(parents=True, exist_ok=True)
    plist = directory / (LABEL + ".plist")
    domain = f"gui/{os.getuid()}"
    config = dict(Label=LABEL, ProgramArguments=[sys.executable, "-I", str(SCRIPT), str(root), "--once"],
                  WatchPaths=[str(root)], RunAtLoad=True, StartInterval=60, ThrottleInterval=2)
    if plist.is_symlink():
        raise ValueError(f"Linked agent definition: {plist}")
    if plist.exists():
        if plistlib.loads(plist.read_bytes()) != config:
            raise ValueError(f"A different discovery agent already exists: {plist}")
        if subprocess.run(["launchctl", "print", f"{domain}/{LABEL}"],
                          capture_output=True).returncode == 0:
            return
    else:
        with plist.open("xb") as stream:
            plistlib.dump(config, stream)
    subprocess.run(["launchctl", "bootstrap", domain, str(plist)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Directory containing your projects")
    parser.add_argument("--once", action="store_true", help="Scan once without installing a login agent")
    args = parser.parse_args()
    root = args.workspace.expanduser().resolve(strict=True)
    if (not root.is_dir() or root in {Path.home().resolve(), Path(root.anchor)}
            or root.is_relative_to(REPO) or (root / ".git").exists()):
        raise ValueError("Choose a dedicated directory containing your projects")
    if not args.once:
        install(root)
        print(f"Automatic discovery enabled for {root}")
    else:
        scan(root)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
