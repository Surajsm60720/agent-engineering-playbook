---
name: evolve-data-contracts
description: Plan, implement, or review schema, data migration, and cross-service contract changes affecting consumers and persisted records.
---

# Evolve data contracts

1. Map authoritative records, readers, writers, consumers, and historical formats. Establish rollout order, rollback expectations, and retention or access boundaries.
2. Choose a compatibility window based on real deployment topology. Handle old and new data, interrupted migration, retries and idempotence. Check with safe local fixtures or authorized test data.
3. Test forward progress, resume, and reversal or recovery. Exercise affected consumers through public interfaces. Record preflight invariants and the key runtime signals for rollout.
4. Treat production migration authorization and engineering readiness as separate. Document prerequisites and evidence for both.
