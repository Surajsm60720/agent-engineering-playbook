#!/usr/bin/env python3
"""Enable automatic skill discovery for one workspace on macOS, Linux, or Windows."""
import argparse
import base64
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


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def provision(project, sources):
    agents = project / ".agents"
    skills = agents / "skills"
    copies = agents / "playbook"
    marker = copies / ".playbook-sync.json"
    manifest = agents / "skills.json"
    git = project / ".git"
    exclude = git / "info/exclude"
    if any(linked(p) for p in (agents, skills, copies, marker, manifest, git,
                                    exclude.parent, exclude)):
        return
    if (project / ".claude/skills").resolve() == skills:
        return
    if git.is_file() or (git.is_dir() and (not exclude.is_file() or (git / "index.lock").exists())):
        return
    if manifest.exists():
        if not marker.is_file():
            return
        if json.loads(manifest.read_text()).get("entries") != MANIFEST["entries"]:
            return
    elif copies.exists():
        return

    links = {}
    fallback = skills / ".playbook-sync.json"
    if linked(fallback):
        return
    managed = json.loads(fallback.read_text()) if fallback.is_file() else {}
    owned = {Path(name).parts[0] for name in managed}
    for src in sources:
        target = skills / src.name
        if target.name in owned and target.is_dir() and not linked(target):
            continue
        if (target.exists() or linked(target)) and target.resolve() != src:
            target = skills / ("playbook-" + src.name)
        if target.name in owned and target.is_dir() and not linked(target):
            continue
        if (target.exists() or linked(target)) and target.resolve() != src:
            raise ValueError(f"Conflicting skill: {target}")
        links[target] = src

    if git.is_dir():
        patterns = ["/.agents/skills.json", "/.agents/playbook/", "/.agents/skills/.playbook-sync.json"]
        patterns.extend("/.agents/skills/" + name for name in owned)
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
            try:
                target.symlink_to(src, target_is_directory=True)
            except OSError as error:
                if sys.platform != "win32" or getattr(error, "winerror", None) not in {5, 1314}:
                    raise
                shutil.copytree(copies / src.name, target)
                managed.update({str(f.relative_to(skills)): hashlib.sha256(f.read_bytes()).hexdigest()
                                for f in target.rglob("*") if f.is_file()})
                fallback.write_text(json.dumps(managed, indent=2) + "\n")


def scan(root):
    sources = sorted(p for p in SOURCE.iterdir() if (p / "SKILL.md").is_file())
    if not sources:
        raise ValueError("No skills found in the checkout")
    for project in root.iterdir():
        if project.name.startswith(".") or linked(project) or not project.is_dir() or project == REPO:
            continue
        try:
            provision(project, sources)
        except (OSError, ValueError) as error:
            print(error, file=sys.stderr)


def install_macos(root):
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


def install_linux(root):
    directory = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "systemd/user"
    directory.mkdir(parents=True, exist_ok=True)

    def quote(value):
        return '"' + str(value).replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%').replace('$', '$$') + '"'

    command = " ".join(quote(arg) for arg in (sys.executable, "-I", SCRIPT, root, "--once"))
    units = {
        "service": f"[Service]\nType=oneshot\nExecStart={command}\n",
        "timer": "[Timer]\nOnStartupSec=1s\nOnUnitInactiveSec=60s\nAccuracySec=1s\n"
                 "[Install]\nWantedBy=timers.target\n",
    }
    paths = {directory / f"{LABEL}.{kind}": content for kind, content in units.items()}
    for path, content in paths.items():
        if linked(path) or (path.exists() and path.read_text() != content):
            raise ValueError(f"A different discovery unit already exists: {path}")
    for path, content in paths.items():
        if not path.exists():
            with path.open("x") as stream:
                stream.write(content)
    for args in (["daemon-reload"], ["enable", "--now", LABEL + ".timer"]):
        subprocess.run(["systemctl", "--user", *args], check=True)


def install_windows(root):
    def literal(value):
        return "'" + str(value).replace("'", "''") + "'"

    arguments = subprocess.list2cmdline(["-I", str(SCRIPT), str(root), "--once"])
    script = f"""
$ErrorActionPreference = 'Stop'
$name = {literal(LABEL)}
$exe = {literal(sys.executable)}
$arguments = {literal(arguments)}
$existing = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($existing) {{
    if ($existing.Actions.Execute -ne $exe -or $existing.Actions.Arguments -ne $arguments) {{
        throw 'A different discovery task already exists.'
    }}
    exit 0
}}
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute $exe -Argument $arguments
$login = New-ScheduledTaskTrigger -AtLogOn -User $user
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName $name -Action $action -Trigger @($login, $repeat) -Principal $principal -Settings $settings | Out-Null
"""
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded], check=True)


def install(root):
    installers = {"darwin": install_macos, "linux": install_linux, "win32": install_windows}
    if sys.platform not in installers:
        raise ValueError("Automatic discovery requires macOS, Linux with systemd, or Windows")
    installers[sys.platform](root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="Directory containing your projects")
    parser.add_argument("--once", action="store_true", help="Scan once without installing a login agent")
    args = parser.parse_args()
    root = args.workspace.expanduser().resolve(strict=True)
    if (not root.is_dir() or root in {Path.home().resolve(), Path(root.anchor)}
            or root.is_relative_to(REPO) or (root / ".git").exists()):
        raise ValueError("Choose a dedicated directory containing your projects")
    if args.once:
        scan(root)
    else:
        install(root)
        if sys.platform == "win32":
            scan(root)
        print(f"Automatic discovery enabled for {root}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
