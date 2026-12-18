---
name: autoformalization
description: Analyze mathematical statements, dependencies and construct faithful Lean formalizations.
---

# autoformalization

Build OUTPUT/blueprint/BLUEPRINT.md and dependencies.json; list every definition, theorem, source location, quantifier, domain, hypothesis, conclusion, dependency, and proof step. Topologically sort; flag cycles. Translate statements before proofs; use Mathlib definitions where faithful. Save independent statement specifications (not axioms) and exact reviewed statement text/hashes in inventory; lock definitions and statements during proof repair. Compare elaborated types using Lean `#check` and explicit type ascriptions, or prove equivalence of independently formalized propositions. Never strengthen hypotheses, weaken conclusions, redefine objects to trivialize, or use contradictory assumptions. Generate proofs in OUTPUT/lean, preferably single Formalization.lean initially. For conditional mode use explicit theorem parameters with source citations, not hidden axioms. Separate proof-of-statement from reproduction of original argument; alternative proof must be disclosed. Keep incomplete drafts separate from completed file when feasible.
