---
name: validate-ai-features
description: Design or verify model-powered features with representative evals, latency, token usage, cost, and source-grounded behavior.
---

# Validate AI features

- Define representative tasks, failure categories, and quality thresholds before changing prompts or models. Cover uncertainty, malformed tool output, and fallback where the feature relies on them.
- Use safe fixtures and a fixed eval corpus with provenance. Compare on matched workloads. Report quality, latency, tokens, and cost. Keep human review for subjective claims.
- Keep reusable instruction and tool prefixes stable where a provider can cache them and route case-specific context separately. Verify cache reuse through provider metrics. Tie product-level cached results to model, prompt, data, scope and freshness requirements.
- Test streamed, interrupted, and retried flows where applicable. Ask for a budget when paid testing is material and none was given. Name any unverified release risk.
