#!/usr/bin/env python3
"""Launch an isolated personal client from a project in the personal tree."""
import argparse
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


def prepare(state):
    state.mkdir(parents=True, mode=0o700, exist_ok=True)
    codex = state / "codex" / ".codex"
    claude = state / "claude" / ".claude"
    terminals = state / "cursor" / ".grok"
    editor = state / "cursor" / ".cursor"

    for guide in (codex / "AGENTS.override.md", claude / "CLAUDE.md",
                  terminals / "AGENTS.md", editor / "rules" / "personal-engineering.md"):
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


def launch_spec(client, state, project, args, inherited):
    for arg in args:
        if arg.split("=", 1)[0] in {"--cwd", "--cd", "-C"} or arg.startswith("-C/"):
            raise ValueError("Set the project with --project on the personal launcher")
    profile = state / ("cursor" if client == "cursor-cli" else client)
    env = dict(inherited)
    for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "GROK_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
                "XDG_STATE_HOME", "XDG_CACHE_HOME", "VSCODE_IPC_HOOK_CLI", "CURSOR_CLI"):
        env.pop(key, None)
    env.update(HOME=str(profile), XDG_CONFIG_HOME=str(profile / "config"),
               XDG_DATA_HOME=str(profile / "data"), XDG_STATE_HOME=str(profile / "state"),
               XDG_CACHE_HOME=str(profile / "cache"))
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
    parser.add_argument("client", choices=[*CLIENTS, "sync"])
    parser.add_argument("--project", type=Path, default=Path.cwd())
    options = parser.parse_args(cli)
    home = Path.home()
    state = home / ".local" / "share" / "agent-engineering-playbook"
    project = REPO if options.client == "sync" else personal_project(options.project, REPO.parent)
    prepare(state)
    if options.client == "sync":
        print(f"Profiles linked to {REPO}")
        return
    argv, env = launch_spec(options.client, state, project, passthrough, os.environ)
    binary = shutil.which(argv[0])
    if binary is None:
        raise ValueError(f"Executable missing from PATH: {argv[0]}")
    os.chdir(project)
    os.execve(binary, argv, env)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
