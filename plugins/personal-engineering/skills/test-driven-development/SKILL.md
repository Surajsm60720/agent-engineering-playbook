---
name: test-driven-development
description: Implement new behavior or a bug fix test-first, using a public interface and a focused red-green-refactor loop.
---

# Test-driven development

1. Name one observable behavior and choose the existing public interface that exercises it. Use a test seam close enough to diagnose failure and broad enough to catch the real regression. Keep stable behavior covered through refactors.
2. Add one failing example and run it. Confirm it fails for the intended reason. Derive the expected value independently from the contract, a worked example, or a known fixture.
3. Implement the smallest vertical slice and rerun the same example. Add the next behavior only after the first is green. Refactor with green tests when the result needs it.
4. Assert on results users or callers can observe. Use real in-process collaborators and substitute external systems only where necessary, keeping the substitute faithful to their contract. Avoid private-method mocks and assertions that repeat the implementation.
5. Run the relevant neighboring tests. Record the command, the original failure and the passing result. If a focused seam could not capture the issue, state what the chosen check covers.
