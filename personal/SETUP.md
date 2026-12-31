# Personal profiles

Link `tools/personal_agent.py` as `personal-agent` on your PATH. Run `personal-agent --help` to list available clients. Start from a project directory or pass `--project` with its path. The launcher resolves symbolic links before checking workspace boundaries.

## Local configuration

Optional routes live in `routes.json` under the launcher’s local state directory. Each entry is keyed by executable name. Set `roots` to an array of absolute workspace paths. The default is the directory containing the checkout.

A route uses the client’s existing settings by default. Use `unset` to omit environment variables from the session. For an isolated profile, set `profile` to a relative configuration directory and optionally set `guide` to the instruction filename.

Run `personal-agent sync` after updating the checkout. It refreshes profile links and workspace copies marked by `.playbook-sync.json`. Resolve any local edits reported during sync before retrying. Start a fresh session to pick up changes.

## Automatic skill discovery on macOS

From the playbook checkout, run this command with Python 3.9 or later. Replace the example path with a dedicated directory containing your projects.

```sh
python3 tools/install_discovery.py /path/to/projects
```

The installer registers a login agent for your account. It scans existing projects and watches for new ones. Keep the checkout and Python installation in place. To scan once without installing a background service, append `--once`.

Create a project directly inside the watched workspace and open it in a compatible client. The agent runs at login, on folder changes and once a minute. If you open a project before the first scan finishes, start a fresh session after the next scan.

The agent prepares each eligible project using the checkout as its source.

- Link each skill into `.agents/skills/` for clients that follow symbolic links.
- Copy the skills into `.agents/playbook/` for clients that require files inside the workspace. Point `.agents/skills.json` at that directory and record file hashes in `.playbook-sync.json`.
- Add the generated paths to `.git/info/exclude` in standard Git repositories so they stay local.

The scan skips hidden folders, symbolic links, the playbook checkout and projects with an unmanaged skill manifest. It also skips linked destinations and Git worktrees with a `.git` file. Client settings still control which skills appear.

After changing a skill, run `personal-agent sync` to refresh managed copies. Linked skills follow the checkout directly.

To stop discovery, unload the agent and remove its definition. Existing project files stay in place.

```sh
launchctl bootout "gui/$(id -u)/local.playbook.discovery"
rm ~/Library/LaunchAgents/local.playbook.discovery.plist
```

## Checkpoint, resume, and audit

Use `checkpoint` before pausing, `resume-work` in a fresh session and `context-audit` to inspect context usage. See the [context and usage standard](CONTEXT.md).

## Direct response

The personal guide enables `direct-response` by default. Local workspace rules preserve existing custom rules and use Git’s local exclude file where available.
