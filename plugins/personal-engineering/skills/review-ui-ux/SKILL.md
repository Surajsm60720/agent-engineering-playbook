---
name: review-ui-ux
description: Review or polish an existing interface for visual craft, usability, accessibility, responsive behavior, and interaction resilience. Use for a UX critique, design audit, or final quality pass.
---

# Review UI/UX

## Establish the baseline

- Read the project's design system or guidance and inspect the surrounding screens. Identify the user's task and the relevant states. Capture the current view through the app's normal browser, simulator, or device workflow when it is available.
- Scale the review to the change. A copy edit needs its affected state checked. A redesign or release review needs representative journeys and viewports. Treat an audit as findings unless the request includes edits.

## Check the interface

- **Hierarchy and composition.** Make the primary task easy to find. Check reading order, layout, typography, spacing, contrast, content density, and alignment with project tokens and components. On a public site, verify that the page answers what the product does, who it serves, and what a visitor can do next. Use real product evidence and imagery when available.
- **Interaction and accessibility.** Exercise keyboard order, visible focus, labels and roles, dialog focus return, and touch ergonomics where relevant. Check reduced motion and supported themes. Keep motion tied to state or feedback. Prefer browser or platform accessibility tools to guessing from screenshots.
- **Responsive and resilient behavior.** Use narrow and wide layouts and test realistic long or localized text. Check loading, empty, error, success, disabled, and retry states that matter to the flow. Verify that recovery keeps needed input and avoids duplicate actions. Evaluate zoom or large text where supported.
- **UX copy and onboarding.** Use the product's terminology. Make labels say what actions do. Give empty and error states a clear next step. Reduce unnecessary steps and verify that a first-time user can reach the first useful outcome.
- **Implementation.** Reuse project primitives and design tokens. Check for layout shift, unnecessary loading, and interaction delays where they affect the journey. Measure before claiming a performance improvement.

## Close the review

Report the highest-impact issues with the screen, state, and user consequence. If editing, make focused fixes, then replay the changed journey and inspect the result at relevant widths or device settings. Include screenshots or run evidence when they help explain a finding. State which checks were blocked or outside the review.

Use the [visual critique prompts](references/visual-critique.md) for a deeper visual pass. Inspect screenshot attachments before using them as evidence of appearance.
