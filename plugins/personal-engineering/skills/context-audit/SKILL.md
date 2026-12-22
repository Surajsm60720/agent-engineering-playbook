---
name: context-audit
description: Diagnose context growth or a usage spike in a personal coding session using available measurements.
---

# Context audit

1. Confirm the session is for a personal project. Use usage and context figures the current host exposes or the user supplies. Ask for a screenshot or small excerpt if it would change the diagnosis. Avoid scanning past sessions or printing raw transcripts. In Claude Code, `/usage` and `/context` can provide numbers. In Codex, use available context and usage indicators. For Cursor, use the figures shown by the user's client or dashboard.
2. Distinguish cumulative usage from per-request context, cache reads from uncached input or separately reported writes, and the usage reset from cache retention. Compare before and after a resume, compaction, or fresh conversation when evidence exists. Mark measurements, likely causes, and unknowns separately. Avoid estimating subscription percentages from token counts alone.
3. Identify the largest evidenced drivers among instructions, history, tool output, attachments, and parallel agents. Give up to three concrete changes, ordered by likely impact. Recommend a checkpoint and fresh conversation after a long pause when the old thread is large. Keep the audit read-only.
