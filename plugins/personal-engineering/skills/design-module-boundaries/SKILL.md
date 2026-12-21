---
name: design-module-boundaries
description: Design or review a concrete module interface, state owner, adapter, or testing seam for a change that crosses code boundaries.
---

# Design module boundaries

- Read the code and consult the domain glossary and relevant ADRs when present. Sketch representative callers before picking signatures. Capture each interface's invariants, failure conditions and ordering rules alongside its types.
- Aim for a small interface that delivers substantial behavior. Try deleting a proposed abstraction mentally. If little knowledge moves into callers, the abstraction has little value. Use a seam where it isolates a real dependency or variation, and put framework and I/O adapters there.
- Model the states the domain can actually reach. Parse external data at its boundary, give mutable state one owner where possible, and design retries to converge. Separate independent concurrent writers before adding serialization.
- Check the new shape with one real caller and one behavioral test. Stage caller migration in verifiable slices. Remove obsolete private APIs after their callers move and honor public compatibility requirements.
