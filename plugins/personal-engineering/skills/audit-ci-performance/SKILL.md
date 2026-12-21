---
name: audit-ci-performance
description: Find the sources of CI runtime, queue delay, or runner spend using workflow definitions and job timings.
---

# Audit CI performance

1. Separate queue time from execution time. Identify the provider, sampled runs, trigger and baseline. Compare similar successful executions and account for retries and cancelled runs. If timing data is unavailable, report configuration findings with their evidence and keep runtime impact unquantified.
2. Trace the critical path through required jobs and dependencies. Use per-step timing to distinguish checkout, dependency installation, build, tests and artifact transfer.
3. Check cache keys and hit rates, duplicated work, sharding balance, concurrency cancellation, and runner choice. Identify which changes affect wall time versus billed time. Use the provider's actual billing model when cost matters.
4. Rank findings by measured impact and effort with a source location or run link. Mark estimates and missing data. Apply requested optimizations without silently weakening required checks, then use $validate-benchmark for any before-and-after performance claim.
