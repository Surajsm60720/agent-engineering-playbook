# Personal profiles

The private repository is the source for the personal instruction file, skills, roles, and plugin metadata. The launcher accepts projects inside the directory containing this checkout. On this Mac, that is `~/codes`. It resolves symbolic links before checking the boundary.

```sh
personal-agent codex --project ~/codes/my-project
personal-agent claude --project ~/codes/my-project
personal-agent cursor --project ~/codes/my-project
personal-agent cursor-cli --project ~/codes/my-project
```

Run the same commands without `--project` from a personal project directory. Use your usual Codex, Claude, or Cursor launch in organization projects under `~/code`.

Personal launches use separate client state in `~/.local/share/agent-engineering-playbook`. Codex and Cursor skills and roles are live links. Claude loads the repository's native plugin once for the launched session. Cursor Editor receives its own user-data and extensions directories. These profiles do not migrate existing sessions, connectors, or sign-in credentials. Sign in with your personal account if a client asks.

To set up the launcher on a different machine, clone the repository under the parent directory containing your personal projects and link `tools/personal_agent.py` into a directory on your PATH as `personal-agent`.

Run `git pull --ff-only` in the private checkout to update the source. The next personal launch creates links for newly added skills. Restart open clients to refresh their catalogs. Personal settings and project-specific instructions remain in their respective scopes.

## Checkpoint, resume, and audit

Open the project through the personal launcher and use the matching skill name for each workflow.

| Client | Checkpoint | Resume in a fresh conversation | Audit |
| --- | --- | --- | --- |
| Codex CLI | `$checkpoint` | `$resume-work` | `$context-audit` |
| Claude Code | `/personal-engineering:checkpoint` | `/personal-engineering:resume-work` | `/personal-engineering:context-audit` |
| Cursor Editor | `/checkpoint` | `/resume-work` | `/context-audit` |

In Codex desktop, choose the skill from the composer when the personal profile is available there. If a client doesn't show the skill in its menu, ask it to read the named `SKILL.md` under `~/codes/agent-engineering-playbook/plugins/personal-engineering/skills/` and follow it in the current personal project. Use the full path when a launcher gives the client a different home directory.

See the [context and usage standard](CONTEXT.md) for when to use each workflow.
