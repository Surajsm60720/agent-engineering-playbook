# Workflows

## Start a feature

Give the task, user, affected surfaces, and desired result. Use the planning skill to choose one observable vertical slice. When an interface spans layers, use the boundaries skill to define contracts and failure modes. Use the product or public-site design skill for UI, Swift for Apple platform concerns, or TypeScript for package and runtime constraints.

For a significant UI change, brief a UI/UX reviewer on the design direction, the running app, devices, and state paths. Invite app QA to run the highest-risk journeys. Keep criticism grounded in a specific observed consequence. Mark static inspection separately from rendered proof.

## Review and regression

For a complex implementation with parallel workers and an independent judge, use [Workhorse](plugins/personal-engineering/skills/workhorse/WORKHORSE.md) to coordinate this workflow and collect manual review feedback.

A sample brief for a consequential change:

```text
Review the candidate revision against the supplied base. Use coordinate-reviewers.
Give code review the changed contracts and their consumers, regression testing the
required suite and existing behavior, and UI review the rendered interaction and
accessibility checks. Give every lane the same revision and a separate scratch
location. Report findings, exact checks, passed/failed/blocked/skipped cases, and
evidence. Do not patch production code during a verification lane.
```

Use native subagents when available and authorized. Otherwise, run separate passes from the same brief. On large changes, give the entire repository's required regression suite to one tester and have other testers cover distinct boundaries or user journeys. A failing baseline belongs in the result even when the current change didn't introduce it.

A review result should identify the revision, command or observation, evidence pointer, user impact, and remaining gap. Use test-first development for an individual implementation, test audit for existing assertion quality, and regression review for the full affected behavior.

## Keep context small

- Keep the always-loaded instruction file stable and short. Put volatile state into a handoff or topic note.
- Open the wiki index, then one or a few matching pages. Follow pointers to source and check exact claims there.
- Record decisions and runnable commands with their owners and evidence. Update affected pages from the diff instead of rebuilding the whole map.
- Track repeated reads or context size when measuring efficiency. Prompt caching and wiki reuse are distinct. Use provider usage data for cache measurements.

## Add tools when the project needs them

| Capability | Fit |
| --- | --- |
| Browser or Playwright | Real web interactions, accessibility checks, screenshots and regression coverage |
| Simulator, XCTest, or platform device tooling | Native interaction and rendering at the supported destination |
| TypeScript or Swift language server | Symbol navigation without repeatedly reading entire packages |
| Project-native tests, linters, and profilers | Executable checks, repeatable performance measurements, and accurate failure signals |
| Design references or design tools | Deliberate visual direction and asset provenance |
| Source-control and CI tools | Read exact candidate checks and release evidence within the user's authorization |

The plugins in this package expose skills. Use the host's existing connectors or the repository's native commands for execution. Keep tool permissions and secrets in the host or repository's approved configuration.
