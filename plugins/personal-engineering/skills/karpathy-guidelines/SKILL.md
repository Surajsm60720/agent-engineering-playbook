---
name: karpathy-guidelines
description: Use for a request to apply Karpathy's coding guidelines, keep an implementation surgical, or reduce speculative complexity in a proposed change.
---

# Karpathy guidelines

- Establish the intended behavior and state any assumption that materially affects it. Inspect the code before guessing. Surface plausible interpretations only when choosing among them would change the result.
- Prefer the smallest complete implementation. Reuse the existing path, and add abstractions, configuration, or compatibility layers only when a supported caller or concrete requirement needs them.
- Keep the diff tied to the request. Follow local conventions, preserve unrelated work, and remove unused code introduced by the change. Each edited area should have a clear reason.
- Translate the request into observable success criteria. For a multi-step change, pair each meaningful slice with a check. Use the real public entry point when it gives stronger evidence than a proxy. Report the result and any remaining unverified assumption.
