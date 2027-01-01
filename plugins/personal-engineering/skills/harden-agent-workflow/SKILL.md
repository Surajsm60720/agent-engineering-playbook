---
name: harden-agent-workflow
description: Run agent evals, fix a recurring agent mistake by proving and enforcing the repo contract, or simplify agent-facing instructions that duplicate enforceable rules.
---

# Harden an agent workflow

1. Collect concrete repeats from review feedback, reverts or the user's corrections. Group the same underlying mistake and identify the simplest valid path a new contributor should follow.
2. Prefer making the mistake structurally hard through a single owner or routine. Then consider a type, validator, lint or focused behavioral test at the right boundary. Prefer a short instruction for judgment calls.
3. Verify that a proposed enforcement catches a historical bad example and accepts a supported good example. Reuse existing checks and make any new diagnostic point to the correction.
4. Update the canonical instruction only where it needs to explain intent, judgment or the supported entry point. Keep genuine exceptions clear. Report what now catches the mistake and where contributors will see it.

## Replay agent decisions

Run `python3 evals.py` from this skill directory. Give only its output to a fresh personal session with the named skills available. Save the JSON reply outside the repo and run `python3 evals.py /path/to/reply.json`. Each case must match every field. Inspect failed decisions against the actual workflow before editing guidance.

The cache example uses anonymized request counts. Other cases simulate risks. Add a sanitized prompt, expected fields and a known bad answer to cases.json when a failure recurs. Keep a separate unseen example for comparison. These probes measure decisions. Verify tool execution separately with a disposable project when behavior depends on files or a running app.

Compare the same cases in clean sessions before and after one change. Record host, model, skill revision, score, failed IDs, elapsed time and available token counts locally. Repeat variable results and keep required failures visible regardless of the total.

For routing changes, replay the capacity, fallback and model evidence cases. Verify the effective client request separately. A correct answer alone does not prove enforcement.
