---
name: impeccable
description: Critique, audit, or polish a rendered interface. Use when the user asks for Impeccable, a design critique with priorities, or a final interaction and layout pass.
---

# Impeccable

Identify one target surface, its main audience and job, and comparable rendered states. Read project design context if present. Use current project colors, type, language and interaction conventions as evidence.

- **Critique:** Inspect the running surface, including its primary action and a fallback state. Evaluate hierarchy, affordance, feedback, accessibility and trust. For each meaningful finding record severity, what was observed, consequence, and smallest useful fix. Use P0 for a blocked critical path, P1 for serious friction, P2 for a quality issue and P3 for polish.
- **Audit:** Check responsive layout, focus and keyboard flow, contrast, semantics, themes, reduced motion, and relevant runtime performance. Separate visual observation, interaction evidence and source inference. State coverage.
- **Polish:** Fix broken paths and missing states first, then align hierarchy, copy, responsive behavior and details. Compare the affected scope at the same sizes and states. Avoid extra decoration or animation by default.

Use a fresh reviewer for substantial work when authorized and available. A single reviewer should report that scope. Use the upstream detector only when installed and explicitly relevant. Treat its findings as leads to verify.

Based on the critique and polish workflows from [Impeccable by Paul Bakaus](https://github.com/pbakaus/impeccable).
