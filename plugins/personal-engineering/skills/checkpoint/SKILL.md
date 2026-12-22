---
name: checkpoint
description: Save a short local handoff when pausing substantial work in a personal project.
---

# Checkpoint

1. Confirm the active personal project and worktree. From it, use `git rev-parse --show-toplevel --absolute-git-dir`, `git branch --show-current`, `git rev-parse --short HEAD`, and `git status --short`. Record an unborn or detached HEAD accurately.
2. Save `personal-agent-checkpoint.md` inside the resolved Git directory. This gives each worktree its own note outside the tracked tree. If Git is unavailable, the Git directory is outside the personal projects directory, or the destination resolves through a symlink, give the handoff in chat or use a local path the user specifies within the personal project.
3. Aim for one screen. Include the timestamp, project/worktree, branch and revision, goal and constraints, meaningful changes and paths, decisions and blockers, checks actually run with results, and the next concrete action. Link to existing evidence instead of copying logs, transcripts, diffs, or screenshots. Omit secrets and private test data.
4. If the note already exists, check whether it describes the same task. For a different unfinished task, preserve that note and ask before replacing it, or give the new handoff in chat. Report where the handoff is and how to resume in a fresh conversation.
