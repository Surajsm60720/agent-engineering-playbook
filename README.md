# Agent Engineering Playbook

Version 1.1.0 brings the original engineering, design, and testing workflows together with the optional Workhorse standard. It includes **34 Agent Skills**, **six agent roles**, project instructions, and a context wiki with a starter mind map. The core works across languages.

## Personal machine setup

Use the [personal profiles](personal/SETUP.md) to keep your own setup tied to this checkout and separate from shared client settings.

[Enable automatic skill discovery](personal/SETUP.md#automatic-skill-discovery) for a directory of projects on macOS, Linux or Windows with one command.

## Start with a project

The installer uses Python 3.9 or later and its standard library. From this directory, preview the files first, then add `--apply` to write them.

```sh
python3 tools/setup_project.py /path/to/web-project --host codex --host claude --host cursor --pack interface --pack typescript --pack delivery --instructions --wiki
python3 tools/setup_project.py /path/to/swift-project --host codex --pack interface --pack swift --instructions --apply
python3 tools/setup_project.py /path/to/tool-or-library --host generic --pack delivery --instructions --apply
```

Repeat `--host` to support several clients. Codex and Cursor desktop share `.agents/skills`. Claude reads `.claude/skills`. Generic clients can read `.engineering/skills` and the Markdown role cards. The installer places role definitions for the selected clients, preserves existing project instructions, and detects conflicting skill or role files before applying. Merge useful defaults into existing project instructions as needed.

| Pack | When to add it |
| --- | --- |
| Core, always included | Scope, planning, contracts, debugging, test-first work, QA, regression, coordination, context, and handoff |
| Interface | Product UI, public sites, motion, UI/UX review, Impeccable, Unslop Anything, and Taste Skill |
| Swift | Swift and native Apple platform work |
| TypeScript | Web, Node, and cross-package TypeScript |
| Systems | Data migrations and formal verification of application state |
| Delivery | Release checks, test audits, benchmarks, and CI tuning |
| AI | Feature evals, latency, caching, cost, and optional direct-response mode |
| Context | Local checkpoints, fresh-session handoffs, and usage diagnosis |
| Workhorse | Parallel implementation, independent verification, release judging, and offline manual review |

Use `--pack all` to install the whole library. Add new skills under `plugins/personal-engineering/skills/<name>/SKILL.md`, assign each to a pack in [packs.json](packs.json), and run the package tests. Edit role definitions in `tools/role-data.json` and regenerate their host adapters with `python3 tools/sync_roles.py --write`.

## Install as a plugin

Use the plugin for the whole bundle. Use the project installer for a smaller selection or when the host has no plugin loader. Choose one skill-loading route for each project.

| Host | How to load |
| --- | --- |
| Codex | Run `codex plugin marketplace add "$PWD"`, then `codex plugin add personal-engineering@personal-workflows`. For plugin mode with native reviewers, copy the desired files from `templates/codex-agents/` to your project's `.codex/agents/`. |
| Claude Code | Run `claude --plugin-dir "$PWD/plugins/personal-engineering"`. For a marketplace install, run `claude plugin marketplace add "$PWD"` and `claude plugin install personal-engineering@personal-workflows`. |
| Cursor | Use the project installer for local editor skills and agents. A compatible CLI can install the packaged plugin with `cursor-agent plugin install "$PWD/plugins/personal-engineering"`. |
| Generic LLM | Supply `templates/AGENTS.md`, the selected skill and role files, and the relevant project facts. Use separate passes if the host has no delegation tool. Agent Plugins clients can load `plugins/personal-engineering`. |

Review the active skill inventory before adding it alongside a similar library. Host permissions govern tool and agent access.

The personal profiles include the [context and usage standard](personal/CONTEXT.md). See [client invocation](personal/SETUP.md#checkpoint-resume-and-audit) to use it.

## Use Workhorse for complex implementation

Add `--pack workhorse` to a project install, or use the skill from the full plugin. Start with `$workhorse` in Codex. The [Workhorse standard](plugins/personal-engineering/skills/workhorse/WORKHORSE.md) builds on the existing implementation, UI/UX, QA, and regression workflows. It adds an orchestrator-led evaluation suite, up to five parallel agents by default with a ceiling of seven (up to ten with an explicit execution policy), an independent judge, and an offline manual review with logged feedback.

## Use it in a session

1. Start from the outcome. For a small change, use the smallest complete path and a check that can catch the failure.
2. For cross-layer work, plan the first working vertical slice. Keep backend and middle-layer contracts testable. For new UI, choose the product or public-site design skill and verify the rendered result.
3. For substantial work, use independent code and regression passes. Add UI/UX review and live QA when the change affects the experience. The coordinating model resolves conflicting findings and repeats checks after fixes.
4. Use the wiki for repeat questions. Link entry points, ownership and decisions back to evidence. Refresh affected topics when source changes and verify consequential claims in source.

See [workflow examples](WORKFLOWS.md), [source notes](SOURCES.md), and the [validation report](validation/RESULTS.md). Run local package checks with `python3 -m unittest discover -s validation -v`.

[Agent Skills specification](https://agentskills.io/specification) · [Codex plugins](https://learn.chatgpt.com/docs/plugins) · [Claude plugin reference](https://code.claude.com/docs/en/plugins/manifest-reference) · [Cursor plugin format](https://cursor.com/docs/plugins/building)

## Check agent decisions

Run `python3 plugins/personal-engineering/skills/harden-agent-workflow/evals.py` to generate a brief for a fresh session with the context and Workhorse packs. Follow the [scoring instructions](plugins/personal-engineering/skills/harden-agent-workflow/SKILL.md#replay-agent-decisions). Use context-audit for tool delays and Workhorse for workload-based concurrency limits.

## Preview or deploy the showcase

Keep publication-ready descriptions, examples and role summaries in `tools/public_catalog.json`. After a catalog change, run `python3 tools/build_catalog.py` and review the generated diff. New names require a public entry. Preview with `python3 -m http.server 8479 --bind 127.0.0.1 --directory site`. Publish the contents of `site/` as static files. The catalog contains public summaries and the font license travels with the site.
