---
name: harden-agent-workflow
description: Fix a recurring agent mistake by proving and enforcing the repo contract, or simplify agent-facing instructions that duplicate enforceable rules.
---

# Harden an agent workflow

1. Collect concrete repeats from review feedback, reverts or the user's corrections. Group the same underlying mistake and identify the simplest valid path a new contributor should follow.
2. Prefer making the mistake structurally hard through a single owner or routine. Then consider a type, validator, lint or focused behavioral test at the right boundary. Prefer a short instruction for judgment calls.
3. Verify that a proposed enforcement catches a historical bad example and accepts a supported good example. Reuse existing checks and make any new diagnostic point to the correction.
4. Update the canonical instruction only where it needs to explain intent, judgment or the supported entry point. Keep genuine exceptions clear. Report what now catches the mistake and where contributors will see it.
