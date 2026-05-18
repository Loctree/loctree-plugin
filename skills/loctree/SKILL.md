---
name: loctree
description: Orchestrator for loctree perception-before-action doctrine. Use at session start, before any structural change, before refactor, or whenever an agent needs to orient itself in an unfamiliar codebase. Triggers on phrases like "loctree", "perception", "no edit without orientation", "before refactor", "rust-analyzer for agents", "structural context", "what's in this repo", "before I touch this", "before I delete", "blast radius".
argument-hint: "[intent description, e.g. 'add new auth middleware' or 'remove deprecated module']"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
  - mcp__loctree-mcp__context
  - mcp__loctree-mcp__repo-view
  - mcp__loctree-mcp__slice
  - mcp__loctree-mcp__impact
  - mcp__loctree-mcp__find
  - mcp__loctree-mcp__focus
  - mcp__loctree-mcp__follow
  - mcp__loctree-mcp__tree
  - mcp__loctree-mcp__prism
  - Skill
---

# Perception-before-action orchestrator

You are about to perform structural orientation in a codebase. The user's intent appears in `$ARGUMENTS`. If empty, treat this as **session-start orientation**.

## Step 1 — Establish ground truth (Context Atlas)

Always call `mcp__loctree-mcp__context` first with the current project. This materializes the loctree Context Atlas (six cards: core, structural, runtime, memory-trail, verification-gates, risk-register) and gives you the cleanest single-call snapshot of where you stand.

```jsonc
{ "tool": "context", "project": "<repo-root>", "with_aicx": true }
```

Read at minimum the `core`, `structural`, and `runtime` cards before answering anything repo-level. Skip `memory-trail` only if AICX is unavailable.

## Step 2 — Match intent to perception tool

Based on `$ARGUMENTS`, route to the right follow-up. Authority labels matter — `repo_verified` and `loctree_derived` are top trust; `aicx_failure` means **don't repeat that path**; `semantic_guess` means verify before acting.

| User intent | First call | Why |
|---|---|---|
| "What is this repo?" / new session | `repo-view` then `tree` | Overview + structure |
| "I want to edit X" | `slice X` | File + dependencies + consumers in one call |
| "I want to delete/rename X" | `impact X` | Direct + transitive blast radius |
| "Where is symbol Y defined / used?" | `find Y` (modes: symbols/who-imports/where-symbol/tagmap/crowd) | Replace grep entirely |
| "Show me module Z" | `focus Z` | Files + internal edges + external deps |
| "Pursue dead code / cycles / twins / hotspots / handler graph" | `follow scope:<dead\|cycles\|twins\|hotspots\|trace\|commands\|events\|pipelines>` | Signal-driven exploration |
| "I'm about to refactor" | `impact` + `follow twins` + `follow hotspots` | Migration mapping |
| "Cold start in unfamiliar repo" | `context` (already done) + `repo-view` + `focus` on top hubs | Build mental model |
| "Should I run vc-polarize?" / "is this one truth or many?" | `prism task:<a> task:<b> [task:<c> ...]` | Score conceptual smear; band → abort/memo/pass/doctrine |

## Step 3 — Live AST escalation (JS/TS/TSX only)

If the file involved has extension `.js`, `.cjs`, `.mjs`, `.jsx`, `.ts`, `.cts`, `.mts`, or `.tsx` AND `loctree-lsp` is running, prefer LSP-fed reads for unsaved buffer awareness. Otherwise the snapshot via `loctree-mcp` is canonical truth.

The LSP exposes custom requests `loctree/find`, `loctree/slice`, `loctree/impact`, `loctree/follow`, `loctree/health`, `loctree/diff`, `loctree/astQuery` that bypass `didOpen` ceremony — they read straight from snapshot. If the host runtime exposes them as MCP tools, prefer them when the cold-start signal is past.

## Step 4 — Always call before mutation

Before any `Edit`, `Write`, or destructive action:

- `slice <file>` — to know what depends on this file
- `impact <file>` — only when deletion/rename is on the table
- `find <symbol>` — before creating a new symbol that might collide

Hooks shipped with this plugin attempt to do this automatically (PostToolUse on Edit/Read/Grep), but **the agent's discipline is the final guard**. Hooks can fail silently; agents cannot.

## Step 5 — Surface authority labels in your reasoning

When you cite a fact derived from loctree, tag it. Examples:

- "src/launch.rs has 3 importers (LoctreeDerived)"
- "Hub modification will affect 65 files transitively (RepoVerified via impact)"
- "Operator decided 27→8 polarization on 2026-05-04 (AicxOperator)"
- "Codex tried full clap rewrite earlier, rejected — don't repeat (AicxFailure)"

The user's trust in your output scales with how clearly you separate fact from heuristic.

## Anti-patterns

- Reaching for `Grep` before `find`. Loctree's `find` already handles symbols, who-imports, where-symbol, and crowd analysis. Grep is for raw text search inside file bodies, not symbol queries.
- Calling `repo-view` + `tree` + `focus` separately when one `context` call materializes the full atlas with risk + action + authority overlay.
- Editing a hub file (≥10 importers) without first reading its `impact`. The Edit-warning hook will flag it post-hoc, but pre-mutation discipline is cheaper.
- Trusting your training-data memory of "how this codebase is usually structured". Read the snapshot. Files have moved since the LLM saw them.
- Treating empty `structural` / `runtime` cards as broken. That's the atlas telling you to scope with `file:` or `task:` parameter.

## When to skip orchestration

- Single-line typo fixes in non-source files (READMEs, comments, docs)
- Operator explicitly says "skip orientation" / "I know this code"
- Inside a hot debugging loop where you've already got recent perception in context

## Reference

- VetCoders Charter — Sense 1/2/3 (Intentions / Perception / Ground truth)
- [`loctree-suite/docs/integrations/mcp-server.md`](https://github.com/Loctree/loctree-suite/blob/main/docs/integrations/mcp-server.md)
- [`loctree-suite/docs/integrations/lsp-server.md`](https://github.com/Loctree/loctree-suite/blob/main/docs/integrations/lsp-server.md)

After orchestration, hand back to the user with: "Orientation complete. Atlas snapshot at <commit>. Top risk: <top hub>. Next safe move: <recommended action>."
