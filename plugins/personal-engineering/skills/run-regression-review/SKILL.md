---
name: run-regression-review
description: Plan and run regression verification for a diff, release, or migration across callers, feature journeys, and the repository test suite.
---

# Run a regression review

1. Record the base and candidate revisions and any uncommitted state. Map the diff to changed contracts, reverse callers, journeys, fixtures and release targets. Read project checks and CI to identify required suites.
2. Write a matrix with scenario, layer, check, expected observable result and owner. Include a previously working path, the changed path, and meaningful negative or recovery cases. Consider old data, retries, concurrency, cancellation, and rolling compatibility where relevant.
3. Run the fastest falsifying checks first. Run applicable full regression gates for broad or release-critical changes. Compare unexpected failures against the base. Use isolated services, fixtures and test accounts.
4. For wide changes, run independent code, regression, and UI lanes with the coordination skill. Assign a single full-suite owner. Keep artifacts separate by lane and revision.
5. Mark rows passed, failed, blocked, or skipped. For intermittent paths, record failures out of attempts under comparable conditions. Distinguish a passing build from runtime verification. Recheck affected gates after fixes.

Keep failed test cases separate from failing assertion counts when a test runner reports both.
