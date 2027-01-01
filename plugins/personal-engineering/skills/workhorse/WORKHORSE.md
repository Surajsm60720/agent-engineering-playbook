# Workhorse implementation standard

Use this workflow for complex coding tasks, releases, or requests for independent implementation and verification. Choose how much of it to exercise based on task risk. The main session owns integration and completion.

## Existing workflows

| Need | Reuse from Personal Engineering |
| --- | --- |
| Scope and split implementation | `plan-vertical-slices`, `design-module-boundaries` |
| Coordinate bounded parallel lanes | `coordinate-reviewers` and its reusable briefs |
| Check correctness and existing behavior | `review-change-impact`, `run-regression-review`, `test-driven-development` |
| Inspect the running product | `verify-app-workflows`, `review-ui-ux`, app QA and UI reviewers |
| Check a candidate release | `review-release-readiness` |
| Capture useful corrections | `record-engineering-decisions`, `maintain-context-wiki`, `harden-agent-workflow` |

Workhorse adds implementation ownership and scheduling, an orchestrator-authored evaluation suite, a separate judge, and an offline manual review and feedback format.

## 1. Orchestrator and evaluation suite

The main session owns the requirements and evidence. Before starting workers:

1. Translate the user's ask into durable acceptance IDs. Identify supported callers, existing behavior to preserve, relevant failure cases, and what the user must be able to do.
2. Record the repository and base revision, current user changes, authorized tools and external actions, and the checks the repository normally requires.
3. Create the evaluation suite for the run. Give each row an ID, requirement, scenario, test seam, inputs or fixtures, expected observation, command or procedure, evidence location, and whether it is a required gate. Include correctness cases, edge cases, unaffected behavior, and end-to-end checks through normal product entry points when applicable.
4. Assign each row and implementation slice an owner. Use unique task IDs and dependencies. Plan one small end-to-end path before splitting broad implementation where it helps settle a shared contract.

| ID | Requirement | Scenario | Check | Expected | Evidence | Gate |
| --- | --- | --- | --- | --- | --- | --- |
| AC-01 | Save a changed preference | Save, then reopen through the normal UI | Project UI test or browser steps | The new value persists | Test result and recorded interaction | Required |
| AC-02 | Keep an existing preference if save fails | Inject an authorized test failure, then reopen | Focused behavioral test | Prior value is intact and retry is available | Test output | Required |

Record each row as pending until it has actual evidence. Use a test that can fail when the requirement is broken. If you materially change the criteria, log why and have the affected verification rerun. Keep the original acceptance criteria visible to the judge.

### Optional execution policy

When supplied, reserve each external start through the scheduler against the current candidate. Count retries and keep the review reserve available. Queue temporary contention, block unavailable routes, and escalate only after an evidenced failure on an approved route. A configured built-in executor does not establish an independent review session.

## 2. Implementation workers

Use **up to five concurrent child agents by default** for independent work. Without an execution policy the ceiling is seven. An explicitly supplied execution policy may set a different ceiling up to ten for all live child agents in the run, including verifiers and the judge. A lower host limit wins. The orchestrator does not occupy a child slot. Run additional work in waves and use fewer workers when the task graph provides fewer independent slices.

Size concurrency to the work. Subtract occupied slots from both host and run limits. For heavy jobs, bound new workers by available memory after reserves divided by peak memory per job, rounded down. Serialize access to shared devices and build directories. If capacity is unknown, start one heavy job and measure before adding more. Queue work when capacity runs out.

For recurring bottlenecks compare one worker with small batches on the same inputs. Record elapsed time, successful tasks per minute, peak memory, CPU pressure and retries. Choose the smallest batch within measurement noise of the best throughput. Reduce parallelism when swapping, throttling or failures rise.

Give each worker the task ID, owned paths or isolated worktree, starting revision, contract, acceptance IDs, allowed actions, focused check, and expected handoff. Pass only the context the lane needs, including specific files and evidence links. Avoid copying the full orchestrator transcript. Shared contracts need one owner. Use isolated fixtures or devices where tests can interfere. Workers implement and test their slices, report revisions and evidence, and leave unrelated work intact. Only the orchestrator dispatches children.

Integrate dependency-ready slices as they come back. Record the integrated candidate revision or, for uncommitted changes, an exact snapshot identifier. Local checkpoints are useful when authorized. Keep the release gate tied to the candidate that will actually be delivered.

## 3. Independent verification

Recruit fresh reviewers or testers for the integrated candidate. Implementation self-checks are evidence a verifier can inspect. They are a separate layer from the verification verdict.

- **Code reviewer:** Compare the user requirements and candidate diff, trace callers, and check contracts, failure paths, and important edge cases.
- **Regression tester:** Own the full required suite and run the mapped focused tests. Compare suspicious failures with the baseline. Record the exact command, result counts, and blocked or skipped scope.
- **End-to-end verifier:** Exercise normal user workflows through the app, API, CLI, or simulator. Record actual outcomes and artifacts. Add a UI/UX reviewer for meaningful interface changes.
- Assign one owner to an expensive shared suite and run independent checks in parallel when safe. Verifiers report findings and avoid fixing the candidate themselves. Send verified defects back to implementation, then rerun affected checks on the new candidate.

If the host lacks delegation, simulate the roles in separate passes or fresh sessions. Record which checks were same-session and which were independent.

## 4. Judge and release gate

Run the bundled `workhorse-judge` role on its own. If your host has no named roles, give a fresh reviewer the rubric and the original criteria. The judge independently compares the original requirements and eval rows with the exact integrated revision, source or diff, and observed reports. The judge should inspect enough primary evidence to reproduce or challenge important claims. A screenshot must show the claimed state. A test summary must have a command, candidate reference, and observed outcome.

| Dimension | Points |
| --- | ---: |
| Code correctness and instruction coverage | 40 |
| Edge cases and regression sensitivity | 25 |
| End-to-end verification and evidence | 25 |
| Code quality and reviewability | 10 |

Return a score with reasons and cited evidence for each dimension, failed or unverified acceptance IDs, and one verdict: **pass**, **changes-required**, or **blocked**. A default passing score is 90/100. A failed required check, unresolved material defect, missing required coverage, stale evidence, or unsupported claim prevents a pass regardless of score. If a gate is genuinely inapplicable, record the reason before grading. An agreed exception must be explicit and visible.

The orchestrator resolves disagreements using source, artifacts, or a rerun. A judge's pass is automated review evidence. Record the human manual result separately. When Workhorse is used as a final release gate, the final delivery commit or push requires a passing judge, acceptable manual review, and the user's authorization for that action. Report a pending review honestly.

## 5. Temporary HTML manual review

Create a local HTML file for every Workhorse run, including libraries, CLIs, and backend-only work. Use one or more manual cases for each delivered feature, with safe prerequisites, steps, expected observations, and evidence pointers. Include cases that let a person trace acceptance IDs through task ownership, verifier results, and judge reasoning. Mark prerequisites or inaccessible scenarios as blocked.

The run JSON format is shown in [the example](examples/run.json). The offline helper needs Python 3.9+ and writes one new file per invocation.

```sh
python3 scripts/review.py render run.json workhorse-review.html
```

Open the HTML locally. Check **Reviewed** after performing the case, choose a result, and add a note for a failure, skip, or blocker. Export the review JSON when ready. Review results stay in the browser until exported. Issue a fresh HTML packet after candidate or review case changes. Keep a copy of the exact run JSON used to build the packet.

## 6. Feed back mistakes

```sh
python3 scripts/review.py feedback run.json review.json workhorse-feedback.json
```

The helper validates the run, candidate, packet contents, and case IDs before saving the run log. It records `changes-required` for a failed manual case, `blocked` for skipped, blocked, or pending cases, and `pass` when all cases pass. The judge verdict remains independent. Investigate each confirmed mistake. Record the requirement, what evidence was missed, where the mistake entered the workflow, and what would catch it next time. Apply the smallest durable improvement when appropriate: a test at the public seam, a better verification command, a tighter worker brief, or a project instruction. A memory agent, when available and authorized, can summarize recurring lessons from sanitized logs. The local log is sufficient and works across hosts. Keep credentials and sensitive test data out of both.

## Ready-to-use prompt

```text
Use the Workhorse standard. Act as the orchestrator and write the acceptance and evaluation suite first. Fan out independent implementation slices, with five concurrent agents by default and seven as the maximum unless the active execution policy sets a ceiling of up to ten. Integrate the candidate, assign fresh verification and an independent judge, then give me the offline HTML manual review and record feedback from it. Keep your report tied to the exact candidate and actual evidence.
```
