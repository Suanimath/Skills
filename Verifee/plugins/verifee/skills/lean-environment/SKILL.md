---
name: lean-environment
description: Quickly inspect or explicitly configure a local Lean and Mathlib environment.
---

# lean-environment

Use runner `check --project PROJECT` for lightweight check; it hashes configuration files and checks paths without launching Lean. Cache is only a hint. `doctor --project PROJECT` invokes version commands; may trigger elan installation, so obtain approval if toolchain uncertain. Do not run `lake update`, `lake exe cache get`, full build or install routinely. If missing, explain exact dependency and ask before executing official installation or cache commands. Existing custom Mathlib paths may be valid; inspect Lake configuration. Never modify existing project files without permission. For a new project use official Lake math template only on explicit request. Record project and versions, no invented version.
