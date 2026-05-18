# loctree

Structural perception for AI agents — rust-analyzer for the model.

## What it does

`loctree` is the Claude Code (and Codex) plugin that turns the loctree toolchain
into an agent's default perception layer. Five hooks fire automatically on every
Read / Edit / Grep / Bash and at session start, injecting structural context as
`additionalContext`. Nine MCP tools expose canonical structural queries
(`context`, `repo-view`, `slice`, `find`, `impact`, `tree`, `focus`, `follow`,
`prism`). Live tree-sitter awareness for JS/TS/TSX via `loctree-lsp`. Three
dispatchable agents handle senior structural review, pre-edit briefing, and
phased refactor planning.

One discipline runs through every surface: **no edit without orientation, no
delete without impact, no create without search, no polarize without prism.**

## When to use

- You want agents to stop guessing at file structure and start reading the snapshot
- You're tired of grep returning a 50-character substring from a comment when you asked for a definition
- You need agents to know blast radius before they delete a hub file with 65 transitive consumers
- You want session-start orientation instead of cold-start exploration on every fresh thread
- You're running `vc-polarize` and need the prism gate to choose abort / memo / pass / doctrine
- You need rust-analyzer-grade intelligence for a polyglot codebase (Rust + TS + Python + Shell + Make + Astro + Svelte + Vue + Zig + CSS)

## How it works

`loctree` is three layers stacked over one snapshot:

**Layer 1 — MCP (explicit, deep).** Nine canonical tools wire through `loctree-mcp`
over stdio. The agent calls them by name; structured JSON comes back with authority
labels (`repo_verified`, `loctree_derived`, `aicx_operator`, `aicx_agent`,
`aicx_failure`, `semantic_guess`, `stale_or_unknown`) so reasoning stays grounded.

**Layer 2 — LSP (live tree-sitter).** `loctree-lsp` provides 16 custom requests for
unsaved-buffer awareness in JS/TS/TSX. Cold-start syncs; first request may return
`-32001` until snapshot loads. Other languages route through the MCP snapshot.

**Layer 3 — Hooks (automatic).** Five bash-portable hooks wire through
`hooks.json`:

- `SessionStart` → Agent Context Pack (cached 30 min, keyed on `cwd + HEAD + dirty`)
- `PostToolUse: Grep|Bash` → 9-strategy router (PascalCase, camelCase, snake_case, file paths, directories, multi-term, health keywords)
- `PostToolUse: Read` → slice + impact context for source files
- `PostToolUse: Edit|Write|MultiEdit` → hub-warning at ≥10 importers
- `PreToolUse: Bash` → hint-only `loct find` suggestion on stderr

All hooks fail open. Missing binary / missing snapshot → silent skip, never blocks
the agent.

## Doctrine

Three axioms enforced end-to-end:

1. **Perception over memory** — read the snapshot, not training data.
2. **Intentions retrieval over RAG** — find the *why* of past decisions before re-deciding.
3. **Ground truth over intuition** — run the gates; `cargo test` before claiming "tests pass".

Plus one polarization rule added in 0.2.0: **no `vc-polarize` without prism evidence.**
The `prism` tool scores conceptual smear (0..15) across two or more task framings; the
band (`0..4 abort`, `5..8 memo`, `9..12 pass`, `13..15 doctrine`) drives whether a
polarize dispatch is wasted, deferrable, ready, or doctrinal.

## Requirements

- macOS or Linux (Windows partial — Git Bash or WSL until `run-hook.cmd` ships in 0.3.0)
- Claude Code v1.0+ or any Codex-compatible host
- `loct` CLI v0.10.3+, `loctree-mcp` v0.10.3+ on `PATH`
- `loctree-lsp` v0.10.3+ on `PATH` (optional; only needed for live JS/TS/TSX AST)
- `jq` for JSON parsing in hooks
- Git repository (loctree needs `.git` for snapshot identity)

## Install

```text
/plugin marketplace add Loctree/loctree-plugin
/plugin install loctree
```

Then ensure the toolchain is installed:

```bash
# signed bundle
curl -fsSL https://loct.io/install.sh | bash

# loctree-lsp separately
npm install -g @loctree/loctree-lsp
```

## Pricing

Free for personal use, open-source projects, and startups. No limits on repos
or agents. Enterprise: agents@vetcoders.io.

## Part of

VetCoders 𝚅𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍. Suite — structured AI-guided engineering, convergence,
packaging, and release.

## Registry Metadata

- **description:** Structural perception for AI agents — slice before edit, impact before delete, find before create, prism before vc-polarize. Multi-language code intelligence powered by loctree-mcp (snapshot, polyglot, prism scoring) and loctree-lsp (live tree-sitter, JS/TS/TSX).
- **keywords:** lsp, tree-sitter, structural-analysis, perception, code-intelligence, rust-analyzer-for-agents, impact-analysis, polyglot, prism, vc-polarize, vibecrafted, mcp, claude-code, codex
- **homepage:** https://github.com/Loctree/loctree-suite
- **repository:** https://github.com/Loctree/loctree-plugin
- **documentation:** https://github.com/Loctree/loctree-plugin/blob/main/README.md
- **faq:** https://github.com/Loctree/loctree-plugin/blob/main/docs/FAQ.md
- **license:** MIT

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.`
