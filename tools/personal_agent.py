#!/usr/bin/env python3
"""Launch a client with workspace-scoped settings."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins" / "personal-engineering"
GUIDE = REPO / "personal" / "AGENTS.md"
CLIENTS = ("codex", "claude", "cursor", "cursor-cli")


def personal_project(project, root):
    project = project.resolve(strict=True)
    root = root.resolve(strict=True)
    if not project.is_dir() or not project.is_relative_to(root):
        raise ValueError(f"Select an existing project inside {root}")
    return project


def link(source, target):
    if not source.exists():
        raise ValueError(f"Missing playbook source: {source}")
    if target.is_symlink() and target.readlink() == source:
        return
    if target.exists() or target.is_symlink():
        raise ValueError(f"Existing profile entry: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.symlink_to(source, target_is_directory=source.is_dir())


def cursor_rule(project):
    """Install a local rule for the selected personal workspace."""
    rule = project / ".cursor/rules/personal-direct-response.mdc"
    if any(path.is_symlink() for path in (rule, rule.parent, rule.parent.parent)):
        raise ValueError(f"Refusing a linked rule destination: {rule}")
    content = (REPO / "personal/direct-response.mdc").read_text()
    if rule.exists() and rule.read_text() != content:
        raise ValueError(f"Existing local rule: {rule}")
    git = project / ".git"
    if git.is_dir() and not git.is_symlink():
        exclude = git / "info/exclude"
        if exclude.is_symlink() or exclude.parent.is_symlink():
            raise ValueError(f"Linked Git exclude destination: {exclude}")
        pattern = "/" + rule.relative_to(project).as_posix()
        exclude.parent.mkdir(exist_ok=True)
        if not exclude.exists() or pattern not in exclude.read_text().splitlines():
            with exclude.open("a") as out:
                out.write("\n" + pattern + "\n")
    if not rule.exists():
        rule.parent.mkdir(parents=True, exist_ok=True)
        with rule.open("x") as out:
            out.write(content)


def sync_copies(root):
    """Refresh managed copies and preserve local edits."""
    source = PLUGIN / "skills"
    files = {path.relative_to(source): path.read_bytes() for path in source.rglob("*")
             if path.is_file() and not path.is_symlink()}
    hashes = {str(path): hashlib.sha256(data).hexdigest() for path, data in files.items()}
    for project in root.resolve().iterdir():
        if project.is_symlink() or project.resolve() != project:
            continue
        for name in ("playbook", "skills"):
            destination = project / ".agents" / name
            marker = destination / ".playbook-sync.json"
            if not marker.is_file():
                continue
            if marker.resolve() != marker:
                raise ValueError(f"Linked workspace destination: {destination}")
            previous = json.loads(marker.read_text())
            for path, data in files.items():
                target = destination / path
                if name == "skills":
                    if str(path) not in previous:
                        continue
                if target.resolve() != target:
                    raise ValueError(f"Linked workspace file: {target}")
                if target.exists():
                    current = hashlib.sha256(target.read_bytes()).hexdigest()
                    if current == hashes[str(path)]:
                        continue
                    if current != previous.get(str(path)):
                        raise ValueError(f"Local changes in {target}")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            updated = hashes if name == "playbook" else {k: v for k, v in hashes.items() if k in previous}
            marker.write_text(json.dumps(updated, indent=2) + "\n")

def local_routes(state):
    path = state / "routes.json"
    return json.loads(path.read_text()) if path.is_file() else {}


def route_project(project, route):
    roots = route.get("roots", [REPO.parent])
    project = project.resolve(strict=True)
    if project.is_dir() and any(project.is_relative_to(Path(root).resolve(strict=True))
                                for root in roots):
        return project
    raise ValueError("Select a project inside an allowed workspace")


def prepare_route(state, client, route):
    if "profile" not in route:
        return
    if Path(client).name != client or client in {"", ".", ".."}:
        raise ValueError("Invalid client name")
    directory = state / client / route["profile"]
    guide = directory / route.get("guide", "AGENTS.md")
    if (not directory.resolve().is_relative_to((state / client).resolve())
            or not (state / client).resolve().is_relative_to(state.resolve())
            or guide.parent != directory):
        raise ValueError("Invalid profile directory")
    link(GUIDE, guide)
    link(PLUGIN / "skills", directory / "skills")


def prepare(state, overrides=()):
    state.mkdir(parents=True, mode=0o700, exist_ok=True)
    codex = state / "codex" / ".codex"
    claude = state / "claude" / ".claude"
    terminals = state / "cursor" / ".grok"
    editor = state / "cursor" / ".cursor"

    for guide in (codex / "AGENTS.override.md", claude / "CLAUDE.md",
                  terminals / "AGENTS.md", editor / "rules" / "personal-engineering.md"):
        if guide.relative_to(state).parts[0] not in overrides:
            link(GUIDE, guide)
    for source in sorted((PLUGIN / "skills").iterdir()):
        if not (source / "SKILL.md").is_file():
            continue
        for profile in (codex, terminals, editor):
            link(source, profile / "skills" / source.name)
    for source in sorted((REPO / "templates" / "codex-agents").glob("*.toml")):
        link(source, codex / "agents" / source.name)
    for source in sorted((PLUGIN / "agents").glob("*.md")):
        for profile in (terminals, editor):
            link(source, profile / "agents" / source.name)


def launch_spec(client, state, project, args, inherited, route=None):
    project_flags = {"--cwd", "--cd", "-C", "--add-dir", "--project"}
    for arg in args:
        if arg.split("=", 1)[0] in project_flags or arg.startswith("-C/"):
            raise ValueError("Set the project with --project on the personal launcher")
    if route is not None and "profile" not in route:
        env = dict(inherited)
        for key in route.get("unset", []):
            env.pop(key, None)
        return [client, *args], env
    profile = state / ("cursor" if client == "cursor-cli" else client)
    env = dict(inherited)
    for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "GROK_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
                "XDG_STATE_HOME", "XDG_CACHE_HOME", "VSCODE_IPC_HOOK_CLI", "CURSOR_CLI"):
        env.pop(key, None)
    env.update(HOME=str(profile), XDG_CONFIG_HOME=str(profile / "config"),
               XDG_DATA_HOME=str(profile / "data"), XDG_STATE_HOME=str(profile / "state"),
               XDG_CACHE_HOME=str(profile / "cache"))
    if route is not None:
        return [client, *args], env
    if client == "codex":
        env["CODEX_HOME"] = str(profile / ".codex")
        return ["codex", *args], env
    if client == "claude":
        env["CLAUDE_CONFIG_DIR"] = str(profile / ".claude")
        return ["claude", "--plugin-dir", str(PLUGIN), *args], env
    if client == "cursor-cli":
        env["GROK_HOME"] = str(profile / ".grok")
        return ["cursor-agent", *args], env
    if args:
        raise ValueError("Cursor desktop accepts a project path via --project")
    return ["cursor", "--new-window", "--user-data-dir", str(profile / "editor-data"),
            "--extensions-dir", str(profile / "extensions"), str(project)], env


def main():
    cli, passthrough = sys.argv[1:], []
    if "--" in cli:
        index = cli.index("--")
        cli, passthrough = cli[:index], cli[index + 1:]
    parser = argparse.ArgumentParser(description=__doc__)
    state = Path.home() / ".local/share/agent-engineering-playbook"
    routes = local_routes(state)
    parser.add_argument("client", choices=sorted(set(CLIENTS) | routes.keys() | {"sync"}))
    parser.add_argument("--project", type=Path)
    parser.add_argument("--workspace", type=Path, help="Directory of projects to refresh with sync")
    options = parser.parse_args(cli)
    if options.workspace and options.client != "sync":
        parser.error("--workspace is only for sync")
    route = routes.get(options.client)
    if options.client == "sync":
        prepare(state, routes)
        for client, settings in routes.items():
            prepare_route(state, client, settings)
        sync_copies(options.workspace or REPO.parent)
        print(f"Profiles linked to {REPO}")
        return
    if route is None:
        project = personal_project(options.project or Path.cwd(), REPO.parent)
        prepare(state, routes)
    else:
        project = route_project(options.project or Path.cwd(), route)
        prepare_route(state, options.client, route)
    argv, env = launch_spec(options.client, state, project, passthrough, os.environ, route)
    binary = shutil.which(argv[0])
    if binary is None:
        raise ValueError(f"Executable missing from PATH: {argv[0]}")
    if options.client == "cursor" and project != REPO.parent:
        workspace = REPO.parent / project.relative_to(REPO.parent).parts[0]
        cursor_rule(workspace)
    os.chdir(project)
    os.execve(binary, argv, env)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
