#!/usr/bin/env python3
"""Launch a client with workspace-scoped settings."""
import argparse
import hashlib
import json
import os
import re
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


def execution_args(plan, role, args):
    """Resolve a data-only Antigravity launch without changing host defaults."""
    if not isinstance(plan, dict) or set(plan) != {"host", "planner", "executor", "selector", "limits", "children"}:
        raise ValueError("Invalid execution plan")
    if plan["host"] != "antigravity-cli" or len(args) != 2 or args[0] not in ("-p", "--print"):
        raise ValueError("Execution plan requires agy with a single --print prompt")
    for key in ("planner", "executor", "selector"):
        value = plan[key]
        if (not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,159}", value)
                or value.lower() in {"inherit", "auto", "default"}):
            raise ValueError("Missing explicit model")
    pair = {key: plan[key] for key in ("planner", "executor")}
    if (pair["planner"] == pair["executor"] or "orchestrator" not in plan["selector"]
            or any("orchestrator" in value for value in pair.values())):
        raise ValueError("Invalid orchestrator pair")
    limits = plan["limits"]
    if (not isinstance(limits, dict) or set(limits) != {"concurrentChildren", "totalChildStarts",
                                                       "reservedReviewStarts", "retriesPerTask"}
            or any(type(v) is not int or v < 0 for v in limits.values())
            or not 0 < limits["concurrentChildren"] <= min(10, limits["totalChildStarts"])
            or limits["reservedReviewStarts"] > limits["totalChildStarts"]):
        raise ValueError("Invalid or disabled child budget")
    rules = ("Execution policy active. " + json.dumps(limits, sort_keys=True) +
             ". Never claim an effective model from configuration alone. ")
    if role == "orchestrator":
        flags = ["--model", plan["selector"], "--settings", json.dumps({"orchestrator": pair})]
        rules += ("Only the orchestrator delegates. Use the configured executor for edits. "
                  "Require a scheduler reservation for every external child, including retries. "
                  "Queue when full. Block unavailable routes. Never substitute an inherited model. "
                  "Reserve independent review and judging. A failed required check prevents a pass. ")
    else:
        roles = json.loads((REPO / "tools/role-data.json").read_text())
        roles["implementation-worker"] = ["Implementation", "Edit only the assigned slice and run its check."]
        if role not in roles:
            raise ValueError("Unknown child role")
        child = plan["children"].get(role) if isinstance(plan["children"], dict) else None
        if (not isinstance(child, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,159}", child)
                or child.lower() in {"inherit", "auto", "default"} or "orchestrator" in child.lower()):
            raise ValueError("An explicit child model is required")
        flags = ["--no-server", "--model", child]
        rules += f"Act as {role}. Do not delegate. " + roles[role][1]
    return [*flags, "-p", rules + "\n\nTask\n" + args[1]]


def main():
    cli, passthrough = sys.argv[1:], []
    if "--" in cli:
        index = cli.index("--")
        cli, passthrough = cli[:index], cli[index + 1:]
    parser = argparse.ArgumentParser(description=__doc__)
    state = Path.home() / ".local/share/agent-engineering-playbook"
    routes = local_routes(state)
    parser.add_argument("client", choices=sorted(set(CLIENTS) | routes.keys() | {"sync", "agy"}))
    parser.add_argument("--project", type=Path)
    parser.add_argument("--workspace", type=Path, help="Directory of projects to refresh with sync")
    parser.add_argument("--execution", type=Path, help="Explicit local Antigravity execution plan")
    parser.add_argument("--role", help="Assigned role for a scheduled session")
    options = parser.parse_args(cli)
    if options.role and not options.execution:
        parser.error("--role requires --execution")
    if options.execution:
        if options.client != "agy":
            parser.error("--execution requires agy")
        plan = json.loads(options.execution.read_text(encoding="utf-8"))
        passthrough = execution_args(plan, options.role or "orchestrator", passthrough)
    if options.workspace and options.client != "sync":
        parser.error("--workspace is only for sync")
    route = routes.get(options.client)
    if options.client == "agy" and route is None:
        if not options.execution:
            parser.error("Provide --execution or configure a local agy route")
        route = {}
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
    if options.execution:
        env["PERSONAL_EXECUTION_MANAGED"] = "1"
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
