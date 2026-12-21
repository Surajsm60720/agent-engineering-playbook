---
name: diagnose-regression
description: Find the root cause of a software failure, intermittent bug, or performance regression.
---

# Diagnose a regression

1. Pin the symptom, expected behavior, versions and environment. Preserve an original failing sample when possible. Establish a fast signal through a test, fixture, read-only trace, or normal app workflow. For intermittence, record failures per attempt with the same conditions.
2. Reduce the inputs and steps while retaining the same failure. Compare known-good and bad revisions with the same signal when that narrows the search. For slowdowns, use a comparable workload and profile the affected path to isolate the limiter. Keep sensitive data out of captures.
3. Rank plausible causes and give each a distinct predicted observation. Probe one variable at a time. Trace where the first invariant fails, including the actual dependency version. After repeated failures built on the same assumption, test the assumption directly.
4. Fix the first incorrect state on the supported path. Prove the original symptom clears, run adjacent cases, and remove temporary instrumentation. For an intermittent issue, report the before and after run counts and any residual uncertainty.
