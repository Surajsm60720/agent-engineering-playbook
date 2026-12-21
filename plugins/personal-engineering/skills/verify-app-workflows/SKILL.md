---
name: verify-app-workflows
description: Run evidence-based QA of an application's user journeys or create or refresh a project-local feature map and QA harness.
---

# Verify app workflows

1. Define the target build, environment and highest-risk user journeys. Trace changed surfaces and existing acceptance criteria. Use the project's existing control path, such as a local browser, device runner or CLI.
2. For each journey, record start state, inputs, actions, expected user-visible outcome and a way to reset. Use fixtures or test accounts where applicable. Check negative and recovery paths that can change the verdict.
3. Health-check the target before a run. Capture evidence with route, build, command and observed result. Repeat suspected intermittent journeys under comparable conditions and report failures out of total attempts. Preserve useful evidence through teardown and clean up fixtures or processes created for the run.
4. Distinguish a product defect from a harness limitation, stale documentation or missing access. State which journeys passed, failed, were skipped or were blocked. Apply fixes only within the requested scope and rerun affected journeys.
5. When building a reusable harness, keep a concise feature map with a single documented way to start, check and stop. Validate the instructions from a fresh state. When refreshing it, drive behavior that changed and update stale claims using live evidence.
