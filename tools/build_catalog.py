"""Refresh the static site's public catalog from the portable plugin."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/personal-engineering"


def entry(path, role=False):
    header = path.read_text().split("---", 2)[1].strip().splitlines()
    fields = dict(line.split(": ", 1) for line in header)
    name = fields["name"]
    detail = path.read_text().split("---", 2)[2].strip() if role else examples[name]
    return [name, fields["description"].strip('"'), detail]


examples = json.loads(Path(__file__).with_name("skill_examples.json").read_text())
packs = json.loads((ROOT / "packs.json").read_text())
catalog = {pack: [entry(PLUGIN / "skills" / name / "SKILL.md") for name in names]
           for pack, names in packs.items()}
roles = [entry(path, role=True) for path in sorted((PLUGIN / "agents").glob("*.md"))]
data = json.dumps({"packs": catalog, "roles": roles}, indent=2, ensure_ascii=False)
(ROOT / "site/catalog.js").write_text(f"const catalog = {data};\n")
