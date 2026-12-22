# Sources and attribution

This package contains original skill text adapted from publicly described workflows and the previously curated local skills. It includes no third-party executable helpers, host hooks, design assets, proprietary prompts, or organization instruction trees. The original source licenses govern upstream files.

| Source | Concepts carried forward |
| --- | --- |
| [Karpathy guidelines at 2c60614](https://github.com/multica-ai/andrej-karpathy-skills/tree/2c606141936f1eeef17fa3043a72095b4765b9c2) | Explicit assumptions, proportional changes, and observable checks |
| [Cursor pstack at 6e5454d](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack) | Load-bearing assumptions, verification maps, benchmark discipline, evidence logs, and bounded parallel roles |
| [gstack at 814dd5a](https://github.com/garrytan/gstack/tree/814dd5a49c6e515d22c3c9a48a0acb37d05a4ad0) | Browser QA evidence, test value, review and release gates, CI critical path, and canary monitoring |
| [Matt Pocock skills at 6634aff](https://github.com/mattpocock/skills/tree/6634aff3416b6cd9cc6ac825ab68349096ff35eb) | Vertical slices, module depth, public test seams, falsifiable debugging, and handoff |
| [Karpathy LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) | Canonical evidence, synthesized topics, a governing schema, index-first reads, updates, and lint. The package adds a project mind-map template and revision-aware source checks. |
| Previous local frontend-design, design-taste-frontend, and unslop-anything workflows | Their design direction, product-sensitive art direction, and diagnosis-first UI review inform new portable interface skills. Project and platform requirements govern the actual design choices. |

The portable manifest uses Agent Plugins 1.0 for compatibility with the tested Codex client. Native manifests expose the host-specific capabilities separately. [Agent Plugins schemas](https://agent-plugins.org/schemas)

This package is prepared for local personal use. Review publication rights and marketplace requirements before distributing it.

The Interface pack provides three portable design skills inspired by [Impeccable](https://github.com/pbakaus/impeccable), the existing local Unslop Anything workflow, and the existing local Taste Skill. Their adapters use the same design methods without vendoring platform hooks, detectors, or asset libraries.
