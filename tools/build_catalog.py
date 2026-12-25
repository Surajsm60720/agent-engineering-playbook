"""Publish only reviewed catalog copy. Keep private role and skill bodies local."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/personal-engineering"
public = json.loads(Path(__file__).with_name("public_catalog.json").read_text())
packs = json.loads((ROOT / "packs.json").read_text())
roles = sorted(path.stem for path in (PLUGIN / "agents").glob("*.md"))

if set(public["skills"]) != {name for names in packs.values() for name in names}:
    raise SystemExit("Review public skill entries against packs.json.")
if set(public["roles"]) != set(roles):
    raise SystemExit("Review public role entries against the plugin.")


def skill(name):
    description, workflow, example = public["skills"][name]
    return [name, description, [workflow, example]]


catalog = {
    "packs": {pack: [skill(name) for name in names] for pack, names in packs.items()},
    "roles": [[name, *public["roles"][name]] for name in roles],
}
data = json.dumps(catalog, indent=2, ensure_ascii=False)
(ROOT / "site/catalog.js").write_text(f"const catalog = {data};\n")
