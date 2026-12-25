---
name: review-change-impact
description: Review changed code for correctness, downstream breakage, hidden consumers, or compatibility risk.
---

# Review change impact

1. Establish the base diff and trace the changed logic against the expected behavior and project conventions. Trace affected callers, readers and writers beyond edited files, including fixtures, task runners, background jobs and old data formats.
2. Identify the load-bearing assumption. Follow the less obvious paths such as retries, teardown, dependency version differences, caches and rolling deployments. Preserve supported consumers and distinguish internal migrations from compatibility commitments.
3. Verify the highest-impact assumption with a focused test or a run through the real entry point. Calibrate claims to the evidence you have. A source trace can confirm a control path. A run can establish what occurred for its inputs.
4. Report actionable findings by severity with a file location, triggering condition, consequence and evidence. Include what was checked and the most important unresolved assumption. Use existing repo review and PR conventions.

For changes to permissions, sensitive data, or account boundaries, trace the enforcement point and add focused positive and negative checks for the affected contract. Consult the project’s defensive review procedure when it exists.

Check that routines, branches and abstractions each express a required behavior or invariant. Assess large files by ownership, change coupling and traceability. Split where doing so clarifies a boundary or its verification.

For proposed removals, challenge the claim that code is unused. Trace dynamic registrations, configuration, build scripts, public exports and downstream contracts. Identify the behavior that could regress and a check that would catch it. Keep uncertain deletions in the report for review.
