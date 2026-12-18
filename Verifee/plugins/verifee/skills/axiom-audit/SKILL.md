---
name: axiom-audit
description: Audit Lean declaration dependencies and prohibit hidden admissions.
---

# axiom-audit

Run `python3 RUNNER audit --output OUTPUT --file Formalization.lean Namespace.theorem` for each target (batch names to reduce reload). Actual #print axioms output must be present, no sorryAx or unapproved axioms. Default allowlist propext, Classical.choice, Quot.sound. Inspect all generated code for sorry/admit, unsafe code, custom axioms, untrusted metaprogramming and statement modifications; lexical inspection alone is insufficient. Validate definitions and external assumptions; theorem parameters can hide assumptions without appearing in axiom report. Check project/import provenance and exact source hashes; do not trust mutable logs as cryptographic certificates. Write AXIOM_AUDIT.md.
