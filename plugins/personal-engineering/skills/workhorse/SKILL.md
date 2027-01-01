---
name: workhorse
description: Coordinate substantial implementation work with parallel task ownership, independent verification, evidence-based grading, and a local HTML manual review. Use for workhorse mode or when the user requests this workflow.
---

# Workhorse

The main session owns the requested outcome, task graph, evaluation suite, integration, and final decision to hand off. Follow [the Workhorse standard](WORKHORSE.md) for roles, review gates, and feedback.

- Translate the ask into acceptance cases before dispatch. Give each worker a defined slice, writable paths, a dependency boundary, and a check that can prove the change.
- Run independent work in parallel where supported and authorized. Target up to five child agents when resources allow and cap at seven unless an explicit policy sets a limit of up to ten, including verification and judging. Use fewer for small work or lower host limits. Enforce one concurrency budget in the main session and keep workers from spawning children.
- Use fresh verification agents for the integrated candidate. Verify the actual entry points and relevant regressions. Give an independent judge the original criteria and the observed results. Label any serial fallback clearly.
- Produce one temporary HTML manual-review packet for every Workhorse run. Ask the user to exercise the delivered behavior. Keep its results separate from automated evidence and record any corrections or unresolved items in the run log.
