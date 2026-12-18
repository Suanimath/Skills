---
name: proof-repair
description: Compile generated Lean and repair proof failures with bounded, resource-aware iterations.
---

# proof-repair

Run `python3 RUNNER compile --output OUTPUT --file Formalization.lean --timeout 120`; file path relative to OUTPUT/lean. Use actual diagnostics. Prefer sequential checks, one changed file, reuse prior proofs only with matching source/definition/dependency hashes. No full Mathlib rebuild. Avoid repeated identical errors: after three failures switch tactic or reanalyze, after ten attempts checkpoint and decide whether meaningful progress remains. Never modify locked statements or dependencies to pass. Optional external LSP only on demand; use existing configured server if appropriate, never claim lifecycle control over host-owned server. Do not spawn persistent background processes. Default timeout 120 seconds per invocation, configurable; no fixed overall mathematical deadline. Distinguish timeout, missing dependency, type error and proof gap. Final compile all target files in dependency order; if multiple modules need imports, obtain permission for an isolated Lake project or configure explicitly, not by modifying source project silently.
