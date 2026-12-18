---
name: verification-report
description: Generate evidence-based reports and resumable project state.
---

# verification-report

Maintain OUTPUT/.state/theorems.json as array of objects with source anchor, Lean declaration, statement hash, definition/dependency hashes, proof strategy, kernel status, semantic status, external assumptions and unresolved issues. Update PROGRESS.md after each milestone. Run `python3 RUNNER report --output OUTPUT` to regenerate evidence summary and PERFORMANCE.md. Add independent SEMANTIC_AUDIT.md, AXIOM_AUDIT.md and GAP_ANALYSIS.md and detailed report supplement (runner overwrites REPORT.md only). Explicit statuses: kernel checked, conditional, semantic review required, mismatch, unresolved, library limitation, resource limit, confirmed gap, counterexample, pending. VERIFIED requires current successful compile, audit, justified dependencies, approved semantics and source match; never infer from log alone. Include reproduction commands and project location; runner does not make standalone Lake project automatically. Record unavailable measurements as unavailable. Report actual timings only, and preserve historical records.
