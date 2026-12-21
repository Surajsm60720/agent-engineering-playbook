# Repository guidance

The shared engineering defaults live in [templates/AGENTS.md](templates/AGENTS.md). The optional Workhorse standard lives with [its skill](plugins/personal-engineering/skills/workhorse/WORKHORSE.md).

- Keep skill names and pack membership synchronized in `packs.json`. Use the role source in `tools/role-data.json` and regenerate host adapters with `python3 tools/sync_roles.py --write`.
- Run `python3 -m unittest discover -s validation -v` after changes. Verify both dry-run and apply behavior when changing the project installer.
- Keep personal project evidence, real manual review exports, and credentials outside this repository. Use synthetic fixtures for repeatable tests.
