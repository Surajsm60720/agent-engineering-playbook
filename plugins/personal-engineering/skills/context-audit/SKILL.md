---
name: context-audit
description: Diagnose slow tool calls, context growth or a usage spike in a personal coding session using available measurements.
---

# Context audit

For tool delays use the timing procedure below. For token or cache questions use these steps.

1. Confirm the session is for a personal project. Use usage and context figures the current host exposes or the user supplies. Ask for a screenshot or small excerpt if it would change the diagnosis. Avoid scanning past sessions or printing raw transcripts. In Claude Code, `/usage` and `/context` can provide numbers. In Codex, use available context and usage indicators. For Cursor, use the figures shown by the user's client or dashboard.
2. Distinguish cumulative usage from per-request context, cache reads from uncached input or separately reported writes, and the usage reset from cache retention. Compare before and after a resume, compaction, or fresh conversation when evidence exists. Mark measurements, likely causes, and unknowns separately. Avoid estimating subscription percentages from token counts alone.
3. Identify the largest evidenced drivers among instructions, history, tool output, attachments, and parallel agents. Give up to three concrete changes, ordered by likely impact. Recommend a checkpoint and fresh conversation after a long pause when the old thread is large. Keep the audit read-only.

## Tool timing

Use a bounded trace from the current personal task. For each slow step capture tool, start, end, dependency, retries and outcome. Redact arguments. With incomplete timing, flag unknowns. Separate queueing and network waits from local execution where measurable.

Rank delays by time they add to completion. Overlapping calls lasting 12 and 8 seconds with a shared start block for 12 seconds. Removing the shorter call saves zero wall time. Check repeated reads, serial independent calls, polling, and cache misses. Reuse results only while inputs and permissions match.

For each leading delay give observed time, evidence for the cause, likely saving, risk and a way to reproduce it. For deployed apps include requests per action, transferred bytes and cost per successful action when available. Validate a change on matched workloads with validate-benchmark. Count retries and check output parity.

For policy runs, compare requested routes with client evidence. Treat unobserved model or effort as unknown. Count retries and failures by pool. Use non-overlapping request deltas and keep missing measurements unknown. Never infer quota percentages from tokens.
