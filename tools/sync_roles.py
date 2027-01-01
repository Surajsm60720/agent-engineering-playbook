#!/usr/bin/env python3
"""Check role adapter parity, or regenerate adapters with --write."""
import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tools/role-data.json"
MARKDOWN = ROOT / "plugins/personal-engineering/agents"
TOML = ROOT / "templates/codex-agents"


def adapters():
    for name, (description, body) in json.loads(SOURCE.read_text()).items():
        body += " Follow the assigned scope and inherited permissions. Report blocked work separately."
        desc = json.dumps(description)
        yield MARKDOWN / f"{name}.md", f"---\nname: {name}\ndescription: {desc}\n---\n\n{body}\n"
        yield TOML / f"{name}.toml", (
            f'name = "{name}"\ndescription = {desc}\ndeveloper_instructions = {json.dumps(body)}\n'
        )


def scoped_roles(plan, output):
    """Write private role copies into a fresh directory without touching templates."""
    host = plan["host"]
    fields = {"codex-local": {"model", "model_reasoning_effort"},
              "claude-code": {"model", "effort"}, "opencode": {"model", "variant", "mode"}}
    if host not in fields or set(plan["agents"]) != set(json.loads(SOURCE.read_text())):
        raise ValueError("Expected one compatible setting per role")
    files = {}
    for path, body in adapters():
        if (path.suffix == ".toml") != (host == "codex-local"):
            continue
        values = plan["agents"][path.stem]
        if (set(values) != fields[host] or any(not isinstance(v, str)
                or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*", v)
                or v.lower() in {"inherit", "auto", "default"} for v in values.values())
                or values.get("mode", "subagent") != "subagent"):
            raise ValueError("Invalid role settings")
        sep = " = " if host == "codex-local" else ": "
        extra = "".join(f"{key}{sep}{json.dumps(value)}\n" for key, value in sorted(values.items()))
        files[path.name] = extra + body if host == "codex-local" else "---\n" + extra + body[4:]
    output.mkdir(mode=0o700, exist_ok=False)
    for name, body in files.items():
        (output / name).write_text(body, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--execution", type=Path)
    parser.add_argument("--output", type=Path)
    options = parser.parse_args()
    if options.execution or options.output:
        if not options.execution or not options.output or options.write:
            parser.error("Use --execution with --output and without --write")
        scoped_roles(json.loads(options.execution.read_text(encoding="utf-8")), options.output)
        return 0
    different = []
    for path, content in adapters():
        if options.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        elif not path.is_file() or path.read_text(encoding="utf-8") != content:
            different.append(path.relative_to(ROOT))
    for path in different:
        print(f"Out of sync: {path}")
    return int(bool(different))


if __name__ == "__main__":
    raise SystemExit(main())
