# Integration validation

The playbook integrates the original skills and role library with Workhorse as an optional pack.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s validation -v` | 14 tests passed. Project installation preserves existing instructions and keeps Workhorse opt-in. All four host layouts receive the manual review helper and judge when selected. |
| Bundled skill format validator | All 27 skills passed. |
| Isolated Codex installation | Plugin version 1.1.0 installed and exposed 27 enabled namespaced skills, including Workhorse, with zero skill loading errors. |
| Claude Code | Strict plugin and marketplace validation passed. |
| Cursor-compatible CLI | Plugin manifest validation passed. |
| Workhorse feedback tests | Manual and judge outcomes are independent. The helper rejects mismatched revisions, incomplete reviews, and stale exports after checklist changes. |

Run the package tests locally before publishing workflow changes. Use synthetic fixtures for this repository and keep real project evidence in the relevant project's run folder.
