---
name: swift-engineering
description: Implement or review Swift, SwiftUI, UIKit, AppKit, or Swift Package changes with native UI, concurrency, and Xcode verification.
---

# Swift engineering

- Inspect the project, package, supported deployment targets, schemes, and test plans. Read existing state ownership before adding another observable object or coordinator.
- Trace actor and state ownership. Preserve isolation across task suspension, handle cancellation and retries, and keep long operations off the UI actor. Prefer testing behavior through its domain interface.
- Follow platform navigation, keyboard, pointer, focus and accessibility conventions. Verify Dynamic Type, long text, localization and appearance variants where relevant. Preserve established gestures and test identifiers.
- Run the project’s normal build and tests. Use isolated supported destinations and derived-data paths in parallel. Check state with focused tests and user journeys with UI tests or simulator interaction. Report destinations and targets that actually ran.
