---
name: verify-state-model
description: Design or refresh formal verification for an application's state machine, lifecycle, retry protocol, or concurrent workflow.
---

# Verify a state model

1. Pick a costly failure that normal tests have trouble covering. Trace the implementation and identify the authoritative state, transitions, actors and assumptions. Write the property in domain terms first.
2. Choose an existing suitable tool. Use a bounded state model to explore transition interleavings, or a proof assistant when the property and project justify it. Prefer a single small model with explicit omissions and separate safety and progress properties.
3. Map transitions and initial conditions back to concrete code. Record bounds, environment assumptions and where the implementation could diverge. For an updated implementation, check whether the change affects state, ordering or assumptions before reusing an earlier result.
4. Run the checks on the intended model and show that an intentionally incorrect transition or invalid property produces a failure. Report a minimal counterexample or proof result, including scope and remaining coverage gaps.
