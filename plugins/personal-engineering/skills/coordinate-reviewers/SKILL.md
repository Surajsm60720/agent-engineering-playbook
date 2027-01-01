---
name: coordinate-reviewers
description: Fan out independent testers or reviewers for high-risk changes, multi-surface features, or broad regression work, with a serial fallback.
---

# Coordinate reviewers

1. Decide whether independent lanes will uncover different failures. For a narrow change, run targeted checks directly. For broad work, freeze the candidate revision and identify acceptance criteria, baseline, tools and permissions.
2. Choose roles by risk. A code reviewer traces contracts and callers. A regression tester owns the required suite. A UI reviewer inspects the rendered experience. An app QA tester drives journeys. A context mapper can narrow a large codebase before implementation.
3. Give each lane a question, revision, scope, fixtures, allowed writes, and evidence format. Keep verification read-only with respect to app code. Use isolated worktrees for overlapping implementation, and separate state for tests that need ports, devices, or mutable data.
4. Use native subagents when supported and authorized. Keep the group bounded and avoid nested delegation. With one model, run separate serial passes or fresh chats from the same brief and record the mode.
5. Reconcile findings yourself. Resolve disagreements with current source or a runnable check. Re-run material gates after fixes on the new revision. Record each role, evidence, result, and unverified coverage.

Use the [brief and evidence template](references/brief.md) for independent runs.

When a policy is active, check the assigned route and reserve a fresh session before each review. Queue at capacity. If a named agent can only inherit, use an explicitly routed separate session when available or report the independent lane blocked.
