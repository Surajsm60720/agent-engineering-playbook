# Context and usage management

Use this standard for personal projects launched through `personal-agent`. Keep recent context for active work on the same task. Start a fresh conversation for unrelated work. Before a long break or after a substantial milestone, save a short checkpoint so the next session can pick up from the current worktree.

| Workflow | Use it to |
| --- | --- |
| `checkpoint` | Save the objective, current changes, verification evidence, and next action in a local handoff. |
| `resume-work` | Read the handoff in a fresh chat, check it against Git, and continue with only the relevant project context. |
| `context-audit` | Diagnose context growth or cache misses from the host's available usage evidence. |

A usage window and the prompt cache run independently. After idle time, an old thread can resume with much of its context uncached. Cache reads can still add up over many turns. Use manual compaction when supported and when the task needs continuity. Compaction uses a model request, so save the handoff while you are still working if a long break is coming.

Treat a growing thread or repeated large tool responses as a signal to narrow context. Use the project wiki index, targeted searches, relevant diffs, and concise test output. Load specialist skills and supporting files as the task calls for them. On Workhorse runs, share the lane's scope, relevant files, acceptance criteria, and required evidence. Reuse evidence only when it still applies to the candidate under review.

The checkpoint lives in the active worktree's Git directory. It stays local and outside the working tree. A pasted handoff works when Git is unavailable or when moving between machines.
