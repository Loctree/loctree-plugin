---
name: loctree
description: >
  Claude-specific loctree skill with dual integration: canonical 9 MCP tools
  (context, repo-view, slice, find, impact, focus, tree, follow, prism) for
  explicit queries AND five SessionStart/PostToolUse/PreToolUse hooks for
  automatic context-card injection, Grep/Bash augmentation, Read context,
  Edit hub-warnings, and Bash smart-suggest hints.
---

# Loctree - Codebase Intelligence Skill (Claude)

Loctree provides AST-aware codebase understanding. Unlike text search (grep/ripgrep), loctree understands code structure: symbol definitions, exports, imports, dependencies, dead code, conceptual smear across competing task framings.

## Two Integration Layers

### 1. Automatic (Hooks — zero friction)

Five hooks fire on Claude Code events:

- **`SessionStart`** (`loct-context-card.sh`) — Agent Context Pack at startup/clear/compact, cached 30 min with a key that includes `cwd + HEAD + dirty signature` so stale ContextPacks never resurface after a branch switch or local edit.
- **`PostToolUse: Grep|Bash`** (`loct-grep-augment.sh`) — symbol-aware augmentation with a 9-strategy router for PascalCase / camelCase / snake_case / file path / directory / multi-term / health keywords.
- **`PostToolUse: Read`** (`loct-read-context.sh`) — slice + impact context for any source file Claude opens.
- **`PostToolUse: Edit|Write|MultiEdit`** (`loct-edit-warning.sh`) — hub warning at ≥10 direct consumers.
- **`PreToolUse: Bash`** (`loct-smart-suggest.sh`) — hint-only stderr suggestion (`loct find` hint when the Bash command looks like a symbol query). Complementary to grep_augment, not exclusive.

### 2. Explicit (MCP — preferred for deep analysis)

Nine canonical tools exposed by `loctree-mcp`:

| Tool | When | What you get |
|------|------|-------------|
| `context(project)` | Cold start / new task | Full Agent Context Pack with structural + runtime + risk + memory + verification cards |
| `repo-view(project)` | First contact | Files, LOC, languages, health summary, top hubs |
| `slice(file)` | Before modifying | File + dependencies + consumers in one call |
| `find(name)` | Before creating | Symbol search with 5 modes (symbols / who-imports / where-symbol / tagmap / crowd) |
| `impact(file)` | Before deleting | Direct + transitive consumers (blast radius) |
| `focus(directory)` | Module deep-dive | Files, internal edges, external deps + consumers |
| `tree(project)` | Layout overview | Directory structure with LOC counts |
| `follow(scope)` | Signal pursuit | `dead`, `cycles`, `twins`, `hotspots`, `trace`, `commands`, `events`, `pipelines`, `all` |
| `prism(task=[a, b, ...])` | Before `vc-polarize` | Score 0..15 smear across task framings → abort / memo / pass / doctrine |

Plus `loctree-lsp` (live tree-sitter for JS/TS/TSX) surfaced as custom requests:
`loctree/find`, `loctree/slice`, `loctree/impact`, `loctree/follow`, `loctree/health`,
`loctree/diff`, `loctree/astQuery`, `loctree/contextAtlas`, `loctree/semantic`,
`loctree/aicx`, `loctree/refresh`, `loctree/workspaces`, `loctree/documentChanged`,
`loctree/symbolChanged`, `loctree/scanProgress`, `loctree/openAtlasCard`.

## Hook Augmentation Detail

When you search for code patterns, the Grep hook automatically:

1. **Detects symbol-like patterns** (PascalCase, camelCase, snake_case)
2. **Transforms regex to multi-query** (`A.*B` → `A|B`)
3. **Runs `loct find`** to get semantic matches
4. **Adds context**: definitions, usages, cross-match files, dead code status

**Example**: You grep for `ApiClient.*request` → Hook transforms to `request|ApiClient` → Returns symbol definitions + semantic matches + cross-match files showing where both terms appear together.

## CLI Commands (fallback when MCP unavailable)

### `loct context`

Materialize the Agent Context Pack on disk under `.loctree/context-atlas/`. Six cards
(core, structural, runtime, memory-trail, verification-gates, risk-register) with
authority labels. This is the SessionStart hook's payload — use directly when MCP is
offline.

```bash
loct context
loct context --file src/auth.ts
loct context --task "add SSO"
```

### `loct find <symbol|pattern>`

Search for symbol definitions across the codebase.

```bash
loct find "MyComponent"            # Single symbol
loct find "SymbolA|SymbolB"        # Multi-query (OR)
loct find "canonical_model|vision" # Find related symbols
```

**Output includes:**
- Symbol matches (definitions)
- Semantic matches (similar names)
- Parameter matches (function args)
- Dead code status

### `loct impact <file>`

Analyze what would break if you change a file.

```bash
loct impact src/utils/helpers.ts
```

**Use before refactoring** to understand ripple effects.

### `loct slice <file>`

Get the minimal dependency slice for a file.

```bash
loct slice src/components/Button.tsx
```

Shows only the files needed to understand this file.

### `loct health`

Codebase health report: dead code, cycles, duplicates.

```bash
loct health
```

**Output includes:**
- Dead exports (unused code)
- Circular dependencies
- Duplicate exports (twins)
- Health score (0-100)

### `loct focus <directory>`

Analyze a specific directory's structure.

```bash
loct focus src/api/
```

### `loct query who-imports <file>`

Find all files that import a given file.

```bash
loct query who-imports src/hooks/useAuth.ts
```

### `loct prism --task <a> --task <b>`

Score conceptual smear across two or more task framings before running `vc-polarize`.

```bash
loct prism --task "feature flag rollout" --task "experiment harness"
```

Output is `loctree.prism.v1` JSON with `total_score` (0..15), per-axis breakdown,
band-action recommendation.

## Best Practices

1. **Start with `context()`** (MCP) or `loct context` (CLI) for the full Atlas — six cards beats stitching six tools.
2. **Use `find(name)`** (MCP) or `loct find` (CLI) instead of grep for symbol searches.
3. **Run `slice(file)`** before modifying any file — hooks do this automatically on Read.
4. **Run `impact(file)`** (MCP) or `loct impact` (CLI) before any deletion / rename / breaking-API change.
5. **Run `prism(task=[a, b, …])`** before dispatching `vc-polarize` — abort if `total_score 0..4`, memo if `5..8`, pass if `9..12`, doctrine if `13..15`.
6. **Run `follow("all")`** or `loct health` periodically to catch dead code and cycles.

## Pattern Recognition

The hook automatically recognizes these patterns:

| Pattern Type | Example | Action |
|-------------|---------|--------|
| PascalCase | `MyComponent` | `loct find` |
| camelCase | `handleClick` | `loct find` |
| snake_case | `user_service` | `loct find` or Tauri command |
| File path | `src/utils.ts` | `loct slice` |
| Directory | `src/api/` | `loct focus` |
| Multi-term | `A\|B` or `A.*B` | `loct find "A\|B"` |
| Health keywords | `dead`, `unused`, `cycle` | `loct health` |

## Cross-Match Files

When searching multiple terms, loctree identifies files containing 2+ different terms — these are often the most relevant files for understanding relationships.

## Authority discipline

Every fact derived from loctree carries an authority label. Surface it inline so the user can separate fact from heuristic:

- `repo_verified` (top trust, AST + git state)
- `loctree_derived` (analyzer inference)
- `aicx_operator` (sticky operator intent)
- `aicx_agent` (prior agent outcome — verify before propagating)
- `aicx_failure` (anti-recommendation — don't repeat)
- `semantic_guess` (heuristic, low trust — verify)
- `stale_or_unknown` (re-check)

## Prerequisites

Install loctree binaries:

```bash
# Recommended — signed bundle
curl -fsSL https://loct.io/install.sh | bash

# loctree-lsp ships separately on npm
npm install -g @loctree/loctree-lsp

# Or per-binary
cargo install loctree        # CLI
cargo install loctree-mcp    # MCP server
cargo install loctree-lsp    # LSP daemon
# or
brew install loctree
```

Verify:

```bash
loct --version          # 0.10.3+
loctree-mcp --version   # 0.10.3+
loctree-lsp --version   # 0.10.3+
```

Initialize (creates `.loctree/` cache):

```bash
loct scan
```

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.` with AI Agents by VetCoders (c)2024-2026 LibraxisAI
