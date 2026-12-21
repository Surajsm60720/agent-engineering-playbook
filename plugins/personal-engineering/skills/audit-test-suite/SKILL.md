---
name: audit-test-suite
description: Audit existing tests for weak assertions, duplication, missing behavioral coverage, or safe candidates for retirement.
---

# Audit a test suite

1. Scope the audit to a changed area or behavior. Inventory the runner, test time, fixtures and contracts. Use mechanical scans to shortlist near-duplicates, assertion-light tests and source-shape assertions. Read each candidate before judging its value.
2. Trace each candidate to the production owner and name the unique failure it catches. Check overlapping coverage and history for a regression, public contract or compatibility reason to keep it.
3. When static inspection leaves doubt, run the focused suite against a small deliberate behavior regression in an isolated copy. Check which assertions go red. Remove the experimental change and verify the baseline.
4. Give each candidate an evidence-backed disposition. Retain unique coverage, rewrite brittle assertions at a stable seam, combine overlapping fixtures, or retire coverage only when a stronger check protects the same failure. Apply in-scope changes. When a rewrite follows a deliberate regression check, rerun the same break and confirm the revised test catches it. Restore the implementation and rerun the affected suite.
