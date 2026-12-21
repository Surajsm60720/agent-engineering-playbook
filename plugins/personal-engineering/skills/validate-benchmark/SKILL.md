---
name: validate-benchmark
description: Vet a claimed speedup, slowdown, throughput result, or performance comparison before reporting or acting on the number.
---

# Validate a benchmark

- Write the claim with the workload, unit and target metric. Inspect the harness for what it actually times. Match production-relevant builds, concurrency, data, and cache settings across both sides. Report workload-specific results and cache hit rates when available.
- Check that required work finished inside the timed interval and verify the results. Count failures, retries and successful operations. Separate setup and profiling overhead from the measured operation. Measure cold starts and cache misses explicitly when users encounter them.
- Alternate baseline and candidate against the same environment. Take enough samples to see spread. Report the sample count, central value, variation and any relevant tail latency. Label a single run as a rough estimate.
- Explain the likely limiter with separate profiling evidence when possible. Confirm that a microbenchmark difference changes the user-facing path before claiming an end-to-end gain. Call a difference inconclusive if it is within noise or correctness and parity remain uncertain.
