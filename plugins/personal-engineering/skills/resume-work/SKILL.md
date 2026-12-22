---
name: resume-work
description: Pick up personal project work in a fresh conversation from the local checkpoint or a pasted handoff.
---

# Resume work

1. Confirm the active personal project and worktree. Use `git rev-parse --show-toplevel --absolute-git-dir` to locate `personal-agent-checkpoint.md` inside its Git directory. Read that one note or use the handoff supplied by the user. If it is missing, ask for the task or handoff. If the Git directory resolves outside the personal projects directory or the note is a symlink, use a supplied handoff.
2. Compare the note with the current branch, revision, and `git status --short`. Read only the relevant diff or files and project instructions needed for the next action. Treat the note as historical context. If the worktree, task, or material assumptions differ, surface the discrepancy before relying on it. Reverify a result when its inputs changed.
3. Briefly state what is current, what still needs checking, and the next action. Continue when the user's request authorizes implementation. Preserve existing changes and work from the fresh conversation.
