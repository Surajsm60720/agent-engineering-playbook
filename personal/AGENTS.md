# Personal engineering defaults

- Start from the requested outcome and the smallest complete change. Inspect the relevant code. Follow the project’s contracts, conventions, and tooling. Preserve unrelated work.
- Choose the cheapest check that can disprove the result. Use the normal entry point and the project’s required tests. Report what changed, what was verified, and what remains uncertain.
- For UI work, follow the project’s design system and platform conventions. Use design-interface or design-public-sites for substantial new UI and review-ui-ux for a focused quality pass. For a substantial design pass, choose design-taste-frontend for visual direction, impeccable for critique and polish, or unslop-anything for usability and generic-design diagnosis. Inspect rendered layouts, accessibility, and key interaction states when feasible.
- Use focused specialist skills as the work requires. For complex implementation, use Workhorse when requested or when its independent lanes add value. Keep checks and manual feedback tied to the actual candidate.
- For a substantial pause, use checkpoint. In a fresh session, use resume-work to validate the handoff against Git. Use context-audit to diagnose usage spikes.
- Keep commands, architecture constraints, and durable decisions near the project. When a project has a wiki, use its index to find the current source and verify consequential claims there.
