# Personal profiles

Link `tools/personal_agent.py` as `personal-agent` on your PATH. Run `personal-agent --help` to list available clients. Start from a project directory or pass `--project` with its path. The launcher resolves symbolic links before checking workspace boundaries.

## Local configuration

Optional routes live in `routes.json` under the launcher’s local state directory. Each entry is keyed by executable name. Set `roots` to an array of absolute workspace paths. The default is the directory containing the checkout.

A route uses the client’s existing settings by default. Use `unset` to omit environment variables from the session. For an isolated profile, set `profile` to a relative configuration directory and optionally set `guide` to the instruction filename.

Run `personal-agent sync` after updating the checkout. It refreshes profile links and workspace copies marked by `.playbook-sync.json`. Resolve any local edits reported during sync before retrying. Start a fresh session to pick up changes.

## Automatic skill discovery

From the playbook checkout, run the command for your system with Python 3.9 or later. Replace the example path with a dedicated directory containing your projects.

| System | Command | Background service |
| --- | --- | --- |
| macOS | `python3 tools/install_discovery.py /path/to/projects` | LaunchAgent |
| Linux | `python3 tools/install_discovery.py /path/to/projects` | systemd user timer |
| Windows (PowerShell) | `py -3 tools/install_discovery.py "C:\Projects"` | Task Scheduler via Windows PowerShell |

Keep the checkout and Python installation in place. The service scans the immediate child folders at startup and roughly every minute. macOS also watches for folder changes. If you open a project before the first scan finishes, start a fresh session after the next scan.

Append `--once` to scan without registering a service. This also works on Linux without a systemd user session.

The agent prepares each eligible project using the checkout as its source.

- Link each skill into `.agents/skills/` for clients that follow symbolic links. Windows uses managed copies when link creation is restricted.
- Copy the skills into `.agents/playbook/` for clients that require files inside the workspace. Point `.agents/skills.json` at that directory and record file hashes in `.playbook-sync.json`.
- Add the generated paths to `.git/info/exclude` in standard Git repositories so they stay local.

The scan skips hidden folders, symbolic links, the playbook checkout and projects with an unmanaged skill manifest. It also skips linked destinations and Git worktrees with a `.git` file. Client settings still control which skills appear.

After changing a skill, run `python3 tools/personal_agent.py sync` (Windows: `py -3 tools/personal_agent.py sync`) to refresh managed copies in the directory containing the checkout. For a different directory, append `--workspace` followed by its path. Linked skills follow the checkout directly.

To stop discovery, use the commands for your system. Existing project files stay in place.

**macOS**

```sh
launchctl bootout "gui/$(id -u)/local.playbook.discovery"
rm ~/Library/LaunchAgents/local.playbook.discovery.plist
```

**Linux**

```sh
systemctl --user disable --now local.playbook.discovery.timer
rm "${XDG_CONFIG_HOME:-$HOME/.config}"/systemd/user/local.playbook.discovery.{timer,service}
systemctl --user daemon-reload
```

**Windows (PowerShell)**

```powershell
Unregister-ScheduledTask -TaskName local.playbook.discovery -Confirm:$false
```

## Checkpoint, resume, and audit

Use `checkpoint` before pausing, `resume-work` in a fresh session and `context-audit` to inspect context usage. See the [context and usage standard](CONTEXT.md).

## Direct response

The personal guide enables `direct-response` by default. Local workspace rules preserve existing custom rules and use Git’s local exclude file where available.

## Optional execution policy

For an approved one-shot Antigravity CLI session, pass a trusted local JSON plan to the launcher. The current project must be in scope.

```sh
personal-agent agy --execution /path/to/plan.json -- -p "Inspect the requested change"
```

The plan has host `antigravity-cli`, explicit selector, planner and executor IDs, a children map keyed by role and the four budget limits. The launcher sets the pair for this invocation and supplies a short policy instruction. It accepts a single print prompt to prevent conflicting model or settings flags. Existing client routes still work without this option.

An external scheduler may supply `--role code-reviewer` or another assigned role after reserving a start. Each child uses its own explicit model in a separate CLI session. Missing child IDs block launch. The launcher does not count starts, authenticate a reservation, or install a background scheduler. Use the scheduler for multi-agent runs. Built-in executor activity is managed by the host.

To generate role copies from a trusted model overlay for Codex, Claude Code or OpenCode, run `python3 tools/sync_roles.py --execution /path/to/roles.json --output /path/to/new-directory`. Use a fresh directory outside the repository. Default generated roles stay portable. Keep plans, outputs, client logs and account data local.
