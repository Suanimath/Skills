---
name: mathlib-search
description: Find relevant definitions and theorems in installed Mathlib efficiently.
---

# mathlib-search

Search local Mathlib source using rg or editor search, then confirm declarations with Lean. Use exact signatures and namespace; do not invent lemma names. Cache successful lookups keyed by project toolchain and Mathlib revision, validate when reused. Prefer narrow imports but only optimize after correctness. Optional configured Lean LSP MCP can be used when available and explicitly appropriate. Do not send private theorem statements to remote search without permission.
