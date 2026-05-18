---
name: loctree
description: Codex skill for semantic codebase navigation. Drives loctree-mcp (canonical 9 tools — context, repo-view, slice, find, impact, focus, tree, follow, prism) and falls back to loct CLI when the MCP server is unavailable.
---

# Loctree - Codebase Intelligence Skill (Codex)

Loctree provides AST-aware codebase understanding. Unlike text search (grep/rg), loct understands symbols, imports, exports, dependencies, dead code, and conceptual smear across competing task framings.

## When to use

Trigger when the user asks for:

- "find where this is defined / used"
- "what breaks if I change this file"
- "show minimal context for this file"
- "health / dead code / cycles / duplicates"
- "before refactor" / "blast radius"
- "should we polarize this?" / "is this one truth or many?"
- onboarding to a new repo

## First-shot flow

1. `mcp__loctree-mcp__context` (or `loct context`) — full Agent Context Pack: six cards.
2. `mcp__loctree-mcp__repo-view` (or `loct --for-ai`) — flat overview, languages, top hubs.
3. `mcp__loctree-mcp__find` (or `loct find <sym>`) — definitions + semantic matches.
4. `mcp__loctree-mcp__slice` (or `loct slice <file>`) — minimal context per file.
5. `mcp__loctree-mcp__impact` (or `loct impact <file>`) — blast radius.
6. `mcp__loctree-mcp__follow scope:all` (or `loct health`) — dead, cycles, twins, hotspots.
7. `mcp__loctree-mcp__prism task=[a, b, …]` (or `loct prism --task a --task b`) — score smear before `vc-polarize`.

## MCP tools (preferred surface)

| Tool | Purpose |
|---|---|
| `context(project)` | Six-card Agent Context Pack with authority labels |
| `repo-view(project)` | Files, LOC, languages, top hubs, health summary |
| `slice(file)` | File + dependencies + consumers |
| `find(name)` | Symbols / who-imports / where-symbol / tagmap / crowd |
| `impact(file)` | Direct + transitive blast radius |
| `focus(directory)` | Module deep-dive — files, internal edges, external deps |
| `tree(project)` | Directory structure with LOC |
| `follow(scope)` | dead / cycles / twins / hotspots / trace / commands / events / pipelines |
| `prism(task=[a, b])` | 0..15 smear rubric → abort / memo / pass / doctrine |

When `loctree-lsp` is also wired (custom requests `loctree/find`, `loctree/slice`, `loctree/impact`, `loctree/follow`, `loctree/astQuery`, `loctree/contextAtlas`, etc.), prefer it for unsaved-buffer JS/TS/TSX awareness. Snapshot via `loctree-mcp` remains canonical for cross-file edges.

## CLI fallback

### `loct find <symbol|pattern>`

Search for symbol definitions across the codebase.

```bash
loct find "MyComponent"
loct find "SymbolA|SymbolB"
```

### `loct impact <file>`

Analyze what would break if you change a file.

```bash
loct impact src/utils/helpers.ts
```

### `loct slice <file>`

Get the minimal dependency slice for a file.

```bash
loct slice src/components/Button.tsx
```

### `loct health`

Codebase health report: dead code, cycles, duplicates, health score.

```bash
loct health
```

### `loct focus <dir>`

Analyze a specific directory's structure.

```bash
loct focus src/api/
```

### `loct context`

Materialize the Agent Context Pack on disk under `.loctree/context-atlas/`.

```bash
loct context
loct context --file src/auth.ts
loct context --task "add SSO"
```

### `loct prism --task <a> --task <b>`

Score conceptual smear before `vc-polarize`. Output is `loctree.prism.v1` JSON.

```bash
loct prism --task "feature flag rollout" --task "experiment harness"
```

### `loct --for-ai`

Comprehensive overview optimized for agents.

```bash
loct --for-ai
```

## Best practices

- Start with `context` when entering a new repo. The Atlas already aggregates what `repo-view`, `focus`, `find`, and `follow` would each return separately.
- Prefer `find` over raw rg/grep for symbol discovery. `find` distinguishes definition vs usage; grep cannot.
- Use `impact` before refactors, deletes, and public-API renames.
- Use `slice` for quick context when editing.
- Use `prism` before any `vc-polarize` dispatch. Polarize without prism evidence is wasted dispatch.

## Authority discipline

Every loctree fact carries an authority label. Surface inline:

- `repo_verified` (top trust)
- `loctree_derived` (analyzer inference)
- `aicx_operator` (sticky intent)
- `aicx_agent` (prior agent outcome — verify)
- `aicx_failure` (don't repeat)
- `semantic_guess` (low trust — verify)
- `stale_or_unknown` (re-check)

## Prerequisites

```bash
# Recommended — signed bundle
curl -fsSL https://loct.io/install.sh | bash

# loctree-lsp via npm
npm install -g @loctree/loctree-lsp

# Or per-binary
cargo install loctree
cargo install loctree-mcp
cargo install loctree-lsp
# or
brew install loctree
```

Initialize:

```bash
loct scan
```

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.` with AI Agents by VetCoders (c)2024-2026 LibraxisAI
