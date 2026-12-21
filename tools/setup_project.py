#!/usr/bin/env python3
"""Plan or install the selected portable engineering workflows in an existing project."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "personal-engineering"
PACKS = json.loads((ROOT / "packs.json").read_text(encoding="utf-8"))
SKILLS = {
    "codex": Path(".agents/skills"),
    "cursor": Path(".agents/skills"),
    "claude": Path(".claude/skills"),
    "generic": Path(".engineering/skills"),
}
ROLES = {
    "codex": (ROOT / "templates/codex-agents", Path(".codex/agents")),
    "cursor": (PLUGIN / "agents", Path(".cursor/agents")),
    "claude": (PLUGIN / "agents", Path(".claude/agents")),
    "generic": (PLUGIN / "agents", Path(".engineering/agents")),
}


def add_tree(files, source, destination):
    if not source.is_dir() or source.is_symlink():
        raise ValueError(f"Missing or invalid package directory: {source}")
    for child in sorted(source.rglob("*")):
        if child.is_symlink():
            raise ValueError(f"Unexpected package link: {child}")
        if child.is_file():
            files[destination / child.relative_to(source)] = child


def installation_files(hosts, packs, instructions, wiki):
    files = {}
    selected = set(PACKS) if "all" in packs else set(packs) | {"core"}
    names = {name for pack in selected for name in PACKS[pack]}
    for host in hosts:
        for name in sorted(names):
            source = PLUGIN / "skills" / name
            if not (source / "SKILL.md").is_file():
                raise ValueError(f"Skill {name} has no SKILL.md")
            add_tree(files, source, SKILLS[host] / name)
        source, destination = ROLES[host]
        add_tree(files, source, destination)
        extension = ".toml" if host == "codex" else ".md"
        for pack, role in (("interface", "ui-ux-reviewer"), ("workhorse", "workhorse-judge")):
            if pack not in selected:
                files.pop(destination / f"{role}{extension}", None)
    if instructions:
        for name in ("AGENTS.md", "ENGINEERING.md"):
            files[Path(name)] = ROOT / "templates" / name
        if "claude" in hosts:
            files[Path("CLAUDE.md")] = ROOT / "templates/CLAUDE.md"
    if wiki:
        add_tree(files, ROOT / "templates/wiki", Path("docs/project-wiki"))
    return files


def existing_target(project, relative):
    path = project
    for component in relative.parts:
        if component in {".", ".."}:
            raise ValueError(f"Invalid destination: {relative}")
        path = path / component
        if path.is_symlink():
            raise ValueError(f"Destination traverses a symbolic link: {relative}")
        if path != project / relative and path.exists() and not path.is_dir():
            raise ValueError(f"Destination has a non-directory parent: {relative}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Existing project directory")
    parser.add_argument("--host", action="append", choices=SKILLS, required=True,
                        help="Repeat to support multiple clients in the same project")
    parser.add_argument("--pack", action="append", choices=[*PACKS, "all"], default=[])
    parser.add_argument("--instructions", action="store_true", help="Scaffold missing project instructions")
    parser.add_argument("--wiki", action="store_true", help="Add a starter wiki in docs/project-wiki")
    parser.add_argument("--apply", action="store_true", help="Write files. Default is a read-only plan.")
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error("project must be an existing directory")
    project = args.project.resolve()
    if project in {ROOT, Path.home(), Path(project.anchor)}:
        parser.error("select a project directory")
    if project.is_relative_to(ROOT):
        parser.error("select a project outside the package")
    files = installation_files(args.host, args.pack, args.instructions, args.wiki)
    writes = []
    conflicts = []
    preserved = []
    for relative, template in sorted(files.items()):
        try:
            target = existing_target(project, relative)
            content = template.read_bytes()
            if not target.exists():
                writes.append((target, content))
            elif target.is_file() and target.read_bytes() == content:
                continue
            elif relative in {Path("AGENTS.md"), Path("CLAUDE.md"), Path("ENGINEERING.md")} and target.is_file():
                preserved.append(relative)
            else:
                conflicts.append(relative)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 1
    for relative in preserved:
        print(f"preserve {relative} (merge package guidance if useful)")
    for relative in conflicts:
        print(f"conflict {relative}", file=sys.stderr)
    if conflicts:
        print("Resolve conflicting files before applying this plan.", file=sys.stderr)
        return 1
    for target, content in writes:
        relative = target.relative_to(project)
        print(f"{'create' if args.apply else 'would create'} {relative}")
        if args.apply:
            existing_target(project, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as handle:
                handle.write(content)
    print(f"{'Created' if args.apply else 'Planned'} {len(writes)} files for {', '.join(dict.fromkeys(args.host))}.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
