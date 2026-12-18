# Verifee 0.1.0 — local Codex preview

Verifee is a skills-based Codex plugin plus a Python local runner. Codex performs mathematical translation and proof search; Lean provides actual checking. No separate model API or always-on MCP server is bundled.

## Install in VS Code Codex

1. Extract this archive. Keep hidden directories. Open the extracted Verifee folder in VS Code, or register it from a terminal using `codex plugin marketplace add /absolute/path/to/Verifee` if your Codex CLI supports the command.
2. In a supported Codex plugin picker select the local marketplace `verifee-local` and install Verifee. Local plugin UI availability differs by client; if the VS Code extension does not expose the picker, install through a supported desktop client and check visibility in VS Code after reload. Do not assume this works in every version.
3. Fallback for VS Code: copy the ten directories under `plugins/verifee/skills` into `~/.agents/skills/` (or project `.agents/skills/`) WITHOUT overwriting existing skills. Copy `plugins/verifee/scripts/verifee.py` to a stable path and explicitly tell Codex its absolute location in the prompt. This fallback is skills installation, not plugin installation. The main skill's relative runner path must be overridden with that explicit path.
4. Requires Python 3.9+ and your existing Lean/Lake/Mathlib project. PDF text extraction optionally requires Poppler `pdftotext`; DOCX equations require visual/manual inspection. No automatic network or environment updates.

## Use

In VS Code Codex, invoke Verifee (or `$verifee` if the skill is available):

> Use Verifee to verify ./paper.tex. Output ./verification. Use my existing Lake project at /absolute/path/to/math-project. Full mode. Preserve the source and report unresolved obligations. Run Lean locally.

For resume, specify the existing output. For a changed manuscript use a new output directory and revalidate copied proof candidates. `Doctor` is explicit, not part of every run.

## Local runner

```
python3 plugins/verifee/scripts/verifee.py check --project /path/to/math-project
python3 plugins/verifee/scripts/verifee.py init --source paper.tex --output verification --project /path/to/math-project
python3 plugins/verifee/scripts/verifee.py compile --output verification --file Formalization.lean
python3 plugins/verifee/scripts/verifee.py audit --output verification --file Formalization.lean MyTheorem
python3 plugins/verifee/scripts/verifee.py report --output verification
```

Codex writes the Lean file in `verification/lean/` before compile. The runner uses the existing project's Lake environment, not a duplicated Mathlib installation. Single-file proof is the supported default. Multi-module standalone output requires additional project setup. The runner records real commands, exit codes, hashes, timeouts and axiom output; it does not automatically assert VERIFIED. Source document unchanged. Global environment metadata is written to `~/.verifee`.

## Performance and limitations

Quick check does not invoke Lean. Compilation is per file and bounded; batching audit names reduces import overhead. The plugin does not launch any background process by default. Optional Lean LSP MCP can be configured independently in Codex (see https://github.com/oOo0oOo/lean-lsp-mcp); host controls its lifetime, not this runner. No automatic LSP idle shutdown, CPU/RSS sampler, proof cache or dependency-aware incremental invalidation is implemented yet; skills instruct conservative reuse. No guarantee of proof completion or semantic equivalence. Compiler logs are local evidence, not tamper-proof certificates. Running Lean source executes elaboration code, so use a trusted project and inspect imports/metaprogramming before running; retain Codex sandbox approvals. Runner does not sandbox Lean itself.

## Tests

`python3 -m unittest discover -s plugins/verifee/tests -v`

Tests exercise Python behavior with fake Lean commands. For real local acceptance, follow `LOCAL_TEST.md`. See official packaging docs: https://developers.openai.com/plugins/build/plugins .
