---
name: review-release-readiness
description: Check a specific revision for required CI, reviews, and landing blockers, assemble release evidence, or monitor a requested rollout.
---

# Review release readiness

- Identify the exact head revision, target branch and release surface. Tie relevant review, CI, QA and migration evidence to that revision. Flag stale results, unresolved discussion, red checks, queue blockers and dependencies with their owners.
- For a PR or release note, state the behavior change, why it matters, how it was verified, and what remains open. Link the evidence. Follow the repository's merge and deployment workflow when those actions are authorized.
- For a canary, record baseline health and the small set of read-only checks that reflect the rollout. Use a defined interval and stopping condition. Repeat transient failures to distinguish noise from persistent regressions. Escalate a clear critical issue when observed. State which monitoring signals or access were missing if the canary was blocked.
- End with the observed state and the specific evidence or blocker. A healthy canary speaks only to the routes, signals and period that were checked.
