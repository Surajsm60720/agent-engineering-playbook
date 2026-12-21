#!/usr/bin/env python3
"""Check role adapter parity, or regenerate adapters with --write."""
import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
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
