# Local acceptance

1. Open a known-working Mathlib project; run `lake env lean --version`. Run runner check twice and compare seconds/cache hit. Confirm no downloads.
2. Use examples/sample.md as source, initialize a new output directory with the existing project, copy examples/Sample.lean into output/lean/Formalization.lean.
3. Run compile and audit for `verifee_sample`; confirm exit 0 and audit pass. Generate report.
4. In a separate output directory test `theorem bad : False := by sorry`; compile may pass but audit must fail. Test `axiom bad : False` likewise. Test a false theorem with no proof: compile must fail.
5. Confirm source changes invalidate compile; verify output remains intact. Run semantic audit on a deliberately weakened statement and confirm the agent flags mismatch.
6. In VS Code run end-to-end on sample.md; compare source and generated statement, inspect report, then try research manuscript. Measure actual wall time and memory using Activity Monitor. No benchmark target is guaranteed yet.
