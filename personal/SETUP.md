# Personal profiles

Link `tools/personal_agent.py` as `personal-agent` on your PATH. Run `personal-agent --help` to list available clients. Start from a project directory or pass `--project` with its path. The launcher resolves symbolic links before checking workspace boundaries.

## Local configuration

Optional routes live in `routes.json` under the launcher’s local state directory. Each entry is keyed by executable name. Set `roots` to an array of absolute workspace paths. The default is the directory containing the checkout.

A route uses the client’s existing settings by default. Use `unset` to omit environment variables from the session. For an isolated profile, set `profile` to a relative configuration directory and optionally set `guide` to the instruction filename.

Run `personal-agent sync` after updating the checkout. It refreshes profile links and workspace copies marked by `.playbook-sync.json`. Resolve any local edits reported during sync before retrying. Start a fresh session to pick up changes.

## Checkpoint, resume, and audit

Use `checkpoint` before pausing, `resume-work` in a fresh session and `context-audit` to inspect context usage. See the [context and usage standard](CONTEXT.md).

## Direct response

The personal guide enables `direct-response` by default. Local workspace rules preserve existing custom rules and use Git’s local exclude file where available.
