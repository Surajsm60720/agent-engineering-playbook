const catalog = {
  "packs": {
    "core": [
      [
        "karpathy-guidelines",
        "Use for a request to apply Karpathy's coding guidelines, keep an implementation surgical, or reduce speculative complexity in a proposed change.",
        [
          "Identify the behavior that needs to change, surface assumptions and choose a check that would catch a mistake. Every edited line should trace back to that behavior.",
          "Fix the duplicate save and show which check proves a single click writes once."
        ]
      ],
      [
        "plan-vertical-slices",
        "Turn an agreed idea into an implementation spec or independently verifiable tickets, or review a substantial proposal before coding.",
        [
          "Break a feature into small journeys that cross the required layers. Each slice gets a visible outcome, dependencies and an acceptance check so it can ship on its own.",
          "Split offline drafts into tickets, starting with saving and reopening one draft."
        ]
      ],
      [
        "design-module-boundaries",
        "Design or review a concrete module interface, state owner, adapter, or testing seam for a change that crosses code boundaries.",
        [
          "Trace where state lives and which callers depend on it. Define the smallest public interface that hides the difficult logic and lets tests exercise real behavior.",
          "Map the callers of our pricing rules and propose a boundary for discount calculation."
        ]
      ],
      [
        "diagnose-regression",
        "Find the root cause of a software failure, intermittent bug, or performance regression.",
        [
          "Reproduce a failure with controlled inputs, compare a working revision and isolate the first divergence. Confirm the suspected cause with a focused experiment.",
          "Find why sorting changed after the last release using the same set of records."
        ]
      ],
      [
        "test-driven-development",
        "Implement new behavior or a bug fix test-first, using a public interface and a focused red-green-refactor loop.",
        [
          "Write a failing check through a public entry point, implement enough behavior to pass it, then simplify. Repeat one behavior at a time so failures stay easy to interpret.",
          "Add retry support test-first. Start with a timeout followed by a successful response."
        ]
      ],
      [
        "run-regression-review",
        "Plan and run regression verification for a diff, release, or migration across callers, feature journeys, and the repository test suite.",
        [
          "Map the affected paths, run targeted checks alongside the required suite and compare failures against the base revision. Record exact commands, outcomes and any gaps.",
          "Check that the new filter preserves sorting, pagination and saved searches."
        ]
      ],
      [
        "review-change-impact",
        "Review changed code for correctness, downstream breakage, hidden consumers, or compatibility risk.",
        [
          "Follow a diff through its callers, existing data and public contracts. For each risk, show the triggering condition and a way to verify it. Check dynamic references before recommending a deletion.",
          "Review this renamed field for older mobile clients and stored drafts."
        ]
      ],
      [
        "coordinate-reviewers",
        "Fan out independent testers or reviewers for high-risk changes, multi-surface features, or broad regression work, with a serial fallback.",
        [
          "Assign distinct questions to reviewers working against the same revision. Give each a scope and evidence format, isolate shared resources and reconcile conflicting findings.",
          "Coordinate an accessibility pass and an API compatibility review for this checkout change."
        ]
      ],
      [
        "maintain-context-wiki",
        "Build, query, or refresh a project wiki and mind map for large repositories, long sessions, and repeated investigations.",
        [
          "Keep an index of entry points, decisions and ownership. Link each topic to the source that proves it and refresh only the pages affected by a change.",
          "Update the session lifecycle map and verify its links against the current code."
        ]
      ],
      [
        "record-engineering-decisions",
        "Keep an evidence-linked decision trail or resume a long engineering task where decisions, reversals and next checks must survive a handoff.",
        [
          "Capture the constraint that forced a choice, the alternatives considered and the consequences. Include the conditions that would make the team revisit it.",
          "Record why we chose a local queue and when to reconsider a hosted one."
        ]
      ],
      [
        "harden-agent-workflow",
        "Run agent evals, fix a recurring agent mistake by proving and enforcing the repo contract, or simplify agent-facing instructions that duplicate enforceable rules.",
        [
          "Turn repeated mistakes into replayable cases. Compare a known failure with a valid response, then choose a focused guard or instruction. The included runner scores five decision scenarios.",
          "Turn stale test evidence into a regression case and check both passing and failing examples."
        ]
      ],
      [
        "structure-technical-docs",
        "Design or reorganize a documentation set with distinct tutorials, task guides, reference pages, and design explanations.",
        [
          "Choose the reader’s task and separate setup steps, reference material and rationale. Verify paths and commands so the reader can reproduce the documented result.",
          "Rewrite the onboarding guide around a developer running the first test locally."
        ]
      ],
      [
        "verify-app-workflows",
        "Run evidence-based QA of an application's user journeys or create or refresh a project-local feature map and QA harness.",
        [
          "Drive a real journey in the browser, simulator or CLI with controlled fixtures. Compare what happened to the expected result and capture evidence for failed or blocked steps.",
          "Create a note, restart the app and verify the note is still editable."
        ]
      ]
    ],
    "interface": [
      [
        "design-interface",
        "Design and implement a new or substantially changed product interface across web, desktop, or mobile, using platform conventions and a coherent visual direction.",
        [
          "Organize a product screen around the user’s most frequent action. Reuse the design system and account for keyboard navigation, loading, empty data and recovery from errors.",
          "Design a bulk editor that preserves selections when one update fails."
        ]
      ],
      [
        "design-public-sites",
        "Design or redesign a marketing site, portfolio, landing page, or editorial public web presence with a clear narrative and distinctive visual identity.",
        [
          "Choose a visual direction for the audience, lead with the product in use and make the next action clear. Check responsive crops, navigation, claims and metadata.",
          "Build a public page that shows how a developer can inspect a trace before signing up."
        ]
      ],
      [
        "design-motion",
        "Design or review purposeful product motion, transitions, microinteractions, scroll sequences, or native interaction feedback.",
        [
          "Specify how an interaction starts, changes and settles, including interruptions. Check rapid input, touch and keyboard behavior, then provide equivalent feedback with reduced motion.",
          "Animate the sidebar so it can reverse mid-transition without losing focus."
        ]
      ],
      [
        "review-ui-ux",
        "Review or polish an existing interface for visual craft, usability, accessibility, responsive behavior, and interaction resilience. Use for a UX critique, design audit, or final quality pass.",
        [
          "Walk the main task on real screens. Check hierarchy, focus, labels, touch targets and recovery states. Rank issues by their effect on the user and replay the journey after fixes.",
          "Review mobile checkout at narrow widths and test keyboard-only payment."
        ]
      ],
      [
        "impeccable",
        "Critique, audit, or polish a rendered interface. Use when the user asks for Impeccable, a design critique with priorities, or a final interaction and layout pass.",
        [
          "Compare rendered states of a single surface and prioritize friction by severity. Refine spacing, type, contrast and feedback, then compare the same states again.",
          "Audit the settings panel and polish the highest-impact layout and focus issues."
        ]
      ],
      [
        "unslop-anything",
        "Diagnose and treat generic, AI-looking, or platform-inappropriate interfaces while preserving behavior and established product language.",
        [
          "Look for misleading controls, repetitive containers, filler copy and patterns that feel out of place on the platform. Simplify the screen while preserving its key interactions.",
          "Remove redundant dashboard chrome and check that exports remain easy to find."
        ]
      ],
      [
        "design-taste-frontend",
        "Develop an art direction and composition for a public website, product-facing page, or interface that looks too generic. Use when asked to apply Taste Skill.",
        [
          "Choose an art direction rooted in the product and audience. Set the visual anchor, type scale, palette and spacing rhythm, then check the composition across screen sizes.",
          "Give the docs homepage an editorial direction built around a working code example."
        ]
      ]
    ],
    "systems": [
      [
        "evolve-data-contracts",
        "Plan, implement, or review schema, data migration, and cross-service contract changes affecting consumers and persisted records.",
        [
          "Identify producers, consumers and stored versions before changing a schema. Plan a compatible rollout, verify mixed-version behavior and specify how to recover if deployment stops halfway.",
          "Plan a safe transition from a single address string to structured fields."
        ]
      ],
      [
        "verify-state-model",
        "Design or refresh formal verification for an application's state machine, lifecycle, retry protocol, or concurrent workflow.",
        [
          "Describe valid states and transitions, then challenge invariants with retries, cancellation and out-of-order events. Report the shortest sequence that breaks a guarantee.",
          "Check whether a late search response can replace newer results."
        ]
      ]
    ],
    "delivery": [
      [
        "review-release-readiness",
        "Check a specific revision for required CI, reviews, and landing blockers, assemble release evidence, or monitor a requested rollout.",
        [
          "Match release evidence to the candidate revision. Review rollout order, monitoring and recovery, then identify concrete blockers and the checks needed to resolve them.",
          "Assess whether this build can roll out gradually with the existing rollback path."
        ]
      ],
      [
        "audit-test-suite",
        "Audit existing tests for weak assertions, duplication, missing behavioral coverage, or safe candidates for retirement.",
        [
          "Name the failure each test protects against. Compare overlapping assertions and introduce a deliberate fault in an isolated copy when coverage is uncertain. Retain unique regression checks.",
          "Find duplicate parser tests and prove which ones catch malformed dates."
        ]
      ],
      [
        "validate-benchmark",
        "Vet a claimed speedup, slowdown, throughput result, or performance comparison before reporting or acting on the number.",
        [
          "Compare baseline and candidate under matched inputs, builds and cache conditions. Check correctness, alternate runs and report variation before translating local timings into user impact.",
          "Verify the claimed startup improvement across cold and warm launches."
        ]
      ],
      [
        "audit-ci-performance",
        "Find the sources of CI runtime, queue delay, or runner spend using workflow definitions and job timings.",
        [
          "Separate queue time, build work and retries. Trace the longest chain of dependent jobs and distinguish changes that reduce billed compute from those that shorten the wait.",
          "Find why pull request checks take twelve minutes and rank fixes by measured savings."
        ]
      ]
    ],
    "swift": [
      [
        "swift-engineering",
        "Implement or review Swift, SwiftUI, UIKit, AppKit, or Swift Package changes with native UI, concurrency, and Xcode verification.",
        [
          "Follow the target’s platform and deployment constraints. Review state ownership, actor isolation and task lifetimes, then build the affected scheme and exercise the change on a supported destination.",
          "Fix the detail view so dismissing it cancels its outstanding Swift task."
        ]
      ]
    ],
    "typescript": [
      [
        "typescript-engineering",
        "Implement or review JavaScript and TypeScript across browser, Node, package, and full-stack boundaries.",
        [
          "Trace data from runtime boundaries into the type model. Validate untrusted inputs, narrow uncertain values and check both compiler guarantees and behavior through the public API.",
          "Handle missing API fields without weakening strict typing."
        ]
      ]
    ],
    "ai": [
      [
        "validate-ai-features",
        "Design or verify model-powered features with representative evals, latency, token usage, cost, and source-grounded behavior.",
        [
          "Build a fixed set of representative inputs with quality criteria and fallback cases. Compare model or prompt revisions on accuracy, latency and token cost, retaining human review for judgment calls.",
          "Compare two support prompts on ambiguous tickets and unsupported requests."
        ]
      ]
    ],
    "context": [
      [
        "checkpoint",
        "Save a short local handoff when pausing substantial work in a personal project.",
        [
          "Save the current revision, goal, edits, completed checks and next step in the worktree’s Git directory. When local storage is unavailable, use a short handoff in chat.",
          "Save a handoff before I pause, including which tests still need to run."
        ]
      ],
      [
        "resume-work",
        "Pick up personal project work in a fresh conversation from the local checkpoint or a pasted handoff.",
        [
          "Read the saved handoff or a pasted summary. Compare the branch, revision and local changes with the recorded state, then verify anything that may have gone stale.",
          "Resume the draft feature and flag any changes since the checkpoint."
        ]
      ],
      [
        "context-audit",
        "Diagnose slow tool calls, context growth or a usage spike in a personal coding session using available measurements.",
        [
          "Compare available usage figures across requests and separate cache reuse from new input. For slow tools, trace dependencies and count only the delay that affects completion.",
          "Explain the wait in this build trace and estimate what parallelizing the calls would save."
        ]
      ]
    ],
    "workhorse": [
      [
        "workhorse",
        "Coordinate substantial implementation work with parallel task ownership, independent verification, evidence-based grading, and a local HTML manual review. Use for workhorse mode or when the user requests this workflow.",
        [
          "The coordinator defines acceptance cases, sizes worker batches to available resources and integrates the result. Independent reviewers and a judge check the candidate before a manual walkthrough.",
          "Coordinate the offline sync feature and verify reconnection, conflicts and existing edits."
        ]
      ]
    ]
  },
  "roles": [
    [
      "app-qa-tester",
      "Drive real user journeys in a browser, simulator, device, or CLI.",
      "Use verify-app-workflows. Run assigned journeys against the declared build with isolated fixtures. Capture actions, expected and observed outcomes and artifacts. Repeat intermittent cases. Clean up only state you created. Keep application code unchanged. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ],
    [
      "code-reviewer",
      "Review a diff for correctness, compatibility, readability, and defensive controls.",
      "Use review-change-impact. Trace changed contracts, consumers, old data and reachable failure paths. Report severity, source location, triggering condition, impact and evidence. Keep application code unchanged. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ],
    [
      "context-mapper",
      "Map a large repository to current entry points, ownership, and verification commands.",
      "Use maintain-context-wiki. Read scoped instructions and the relevant topics. Confirm current paths, symbols, contracts and checks. Return a short source-linked map and unknowns. Keep application code unchanged. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ],
    [
      "regression-tester",
      "Run required suites and focused behavioral checks for a candidate revision.",
      "Use run-regression-review. Own the full-suite run. Verify revision, fixtures and commands. Compare suspicious failures against base as feasible. Return test case totals, evidence and blocked checks. Keep application code unchanged. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ],
    [
      "ui-ux-reviewer",
      "Review rendered interfaces for visual craft, task clarity, accessibility and platform fit.",
      "Use review-ui-ux. Inspect rendered screens and interactions. Check hierarchy, typography, focus, touch, motion, responsive or native behavior. Tie findings to a real user consequence. State when the review is static. Keep application code unchanged. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ],
    [
      "workhorse-judge",
      "Independently grade the exact candidate against the Workhorse acceptance suite and observed verification evidence.",
      "Judge the implementation as an independent, read-only reviewer. Compare the user request, original evaluation suite, exact candidate, and actual check evidence. Inspect material claims against code, recorded commands, or artifacts. A newer candidate requires affected checks to be repeated.\n\nScore correctness and instruction coverage out of 40, edge cases and regression sensitivity out of 25, end-to-end evidence out of 25, and code quality and reviewability out of 10. Return points, rationale, cited evidence, and unresolved acceptance IDs. The default passing threshold is 90 out of 100. A failed required check, material unresolved defect, unsupported claim, stale evidence, or missing required coverage prevents a pass regardless of score. Return pass, changes-required, or blocked. Record human review separately. Keep application code unchanged and leave commit, push, and release decisions to the orchestrator and user. Follow the assigned scope and inherited permissions. Report blocked work separately."
    ]
  ]
};
