# Architecture

How the `loctree` plugin integrates with Claude Code and Codex.

## Overview

The plugin is **three layers stacked over one snapshot**. All three answer the same
question — "what is structurally true about this codebase right now" — through
different surfaces.

```
┌────────────────────────────────────────────────────────────────────┐
│                        Claude Code / Codex                          │
├────────────────────────────────────────────────────────────────────┤
│                                                                     │
│ Layer 1: MCP (explicit, deep)                                       │
│   Agent calls mcp__loctree-mcp__<tool>                              │
│     │                                                                │
│     ▼                                                                │
│   loctree-mcp (stdio)                                                │
│   nine canonical tools: context · repo-view · slice · find · impact │
│                         tree · focus · follow · prism                │
│                                                                     │
│ Layer 2: LSP (live AST, JS/TS/TSX)                                  │
│   Custom requests:                                                   │
│     loctree/find · loctree/slice · loctree/impact · loctree/follow  │
│     loctree/astQuery · loctree/contextAtlas · loctree/semantic      │
│     loctree/aicx · loctree/diff · loctree/health · loctree/refresh  │
│                                                                     │
│ Layer 3: Hooks (automatic, zero friction)                           │
│   SessionStart  → loct-context-card.sh   → Agent Context Pack       │
│   PostToolUse:Grep|Bash → loct-grep-augment.sh                      │
│   PostToolUse:Read → loct-read-context.sh                           │
│   PostToolUse:Edit → loct-edit-warning.sh                           │
│   PreToolUse:Bash → loct-smart-suggest.sh                           │
│                                                                     │
└────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                  ┌──────────────────────────┐
                  │  loct CLI / loctree core  │
                  │  AST extraction, snapshot │
                  │  graph, dead-code calc    │
                  └──────────────────────────┘
                              │
                              ▼
                       .loctree/snapshot.json
```

## Layer 1 — MCP (canonical 9 tools)

**Wired in:** `.mcp.json` declares `loctree-mcp` as a stdio MCP server. The agent
calls each tool by name with structured params; output is structured JSON.

| Tool | Purpose |
|------|---------|
| `context(project)` | Full Agent Context Pack with six cards: core, structural, runtime, memory-trail, verification-gates, risk-register |
| `repo-view(project)` | Flat overview — files, LOC, languages, top hubs, health |
| `slice(file)` | File + dependencies + consumers + exports |
| `find(name)` | Symbol search with 5 modes: `symbols`, `who-imports`, `where-symbol`, `tagmap`, `crowd` |
| `impact(file)` | Direct + transitive consumers (blast radius) |
| `focus(directory)` | Module deep-dive — files, internal edges, external deps + consumers |
| `tree(project)` | Directory structure with LOC counts |
| `follow(scope)` | Pursue signals: `dead`, `cycles`, `twins`, `hotspots`, `trace`, `commands`, `events`, `pipelines`, `all` |
| `prism(task=[a, b, …])` | Score conceptual smear (0..15) across task framings → abort / memo / pass / doctrine for `vc-polarize` |

## Layer 2 — LSP (live tree-sitter, JS/TS/TSX)

**Wired in:** `.mcp.json` declares `loctree-lsp` as a stdio server with an
`extensionToLanguage` map. Custom requests bypass `didOpen` ceremony and read
straight from snapshot, with live unsaved-buffer awareness for editor sessions.

Capability surface (advertised on `initialize`):

```
loctree/contextAtlas    loctree/openAtlasCard   loctree/refresh
loctree/scanProgress    loctree/workspaces      loctree/documentChanged
loctree/find            loctree/slice           loctree/impact
loctree/follow          loctree/health          loctree/diff
loctree/semantic        loctree/aicx            loctree/astQuery
loctree/symbolChanged
```

`extensionToLanguage` is parsed by Codex hosts and silently ignored by Claude Code
today (forward-compatible scaffolding).

## Layer 3 — Hooks (automatic)

**Wired in:** `hooks/hooks.json` registers five hooks. All hooks fail open
(skip silently when `loct` / `jq` missing or repo lacks `.loctree/`).

### SessionStart — `loct-context-card.sh`

Emits a `loct context` Agent Context Pack at session startup / `/clear` / `/compact`.

- Cached at `$TMPDIR/claude-loct-card-<scope-hash>` with 30-min TTL
- Scope hash = `sha256(cwd_abs + git_HEAD + dirty_signature)` — branch switches, rebases, and local edits all bust the cache
- `loct context --no-scan` to avoid blocking startup on a missing snapshot
- 10-second hard budget; emits nothing if it times out

### PostToolUse:Grep|Bash — `loct-grep-augment.sh`

Augments grep / `rg` searches with semantic symbol context via a 9-strategy router:

| Pattern type | Detection | Augmentation |
|---|---|---|
| PascalCase | `^[A-Z][a-zA-Z0-9]{2,}$` | `loct find` |
| camelCase | `^[a-z]+[A-Z][a-zA-Z0-9]*$` | `loct find` |
| snake_case | `^[a-z][a-z0-9]*_[a-z_0-9]+$` | `loct find` |
| File path | `*.ts`, `*.rs`, etc. | `loct slice` + `loct impact` |
| Directory | `src/*/` | `loct focus` |
| Multi-term | `A.*B` or `A\|B` | `loct find "A\|B"` |
| Health keywords | `dead`, `unused`, `cycle` | `loct health` |
| Bash filter | Bash command contains `rg`/`grep` | extract pattern, recurse |
| Heavy regex | 3+ nested groups, lookaheads | skip |

Output is capped at 32 KB to prevent context overflow.

### PostToolUse:Read — `loct-read-context.sh`

When Claude reads a source file, hook runs `loct slice <file>` + `loct impact <file>` and injects the result as `additionalContext`.

### PostToolUse:Edit|Write|MultiEdit — `loct-edit-warning.sh`

After every Edit, hook runs `loct impact <file>` and emits a hub-warning if direct consumers ≥ 10 (configurable via `CRITICAL_THRESHOLD`).

### PreToolUse:Bash — `loct-smart-suggest.sh`

Hint-only; emits a `loct find` suggestion on stderr when the Bash command looks like a symbol query. Complementary to `loct-grep-augment.sh` (PostToolUse), not a replacement. Disable independently if too noisy.

## Snapshot (`.loctree/`)

Loctree creates a snapshot of your codebase for fast queries:

```
.loctree/
├── snapshot.json           # Symbol index + import graph
├── context-atlas/          # Materialized Agent Context Pack
│   ├── 00-core-map.md
│   ├── 01-structural.md
│   ├── 02-runtime.md
│   ├── 03-memory-trail.md
│   ├── 04-verification-gates.md
│   ├── 05-risk-register.md
│   └── manifest.md
└── …
```

**Auto-caching**: first call scans the codebase (~15 s on a medium repo) and writes the snapshot. Subsequent calls use the cache (~0.3 s).

## Hook contract

### Input (from Claude Code)

```json
{
  "hook_event_name": "PostToolUse",
  "tool_name": "Grep",
  "tool_input": { "pattern": "useAuth", "path": "src/" },
  "tool_response": { "numFiles": 5 },
  "session_cwd": "/Users/you/myproject"
}
```

### Output (to Claude Code)

```json
{
  "suppressOutput": true,
  "systemMessage": "LOCTREE | sym:2 sem:8 | 287ms",
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "=== Symbol Matches (2) ===\n..."
  }
}
```

## Logging

All hook activity is logged to `~/.claude/logs/loct-hook.log` (override with
`LOCT_HOOK_LOG_FILE`):

```
==== CLAUDE: Grep ====
time:    2026-05-18 10:30:45
pattern: useAuth
path:    src/
result:  5 files

---- LOCT CALL ----
time: 2026-05-18 10:30:45
ms:   287
cmd:  loct find useAuth
output:
  === Symbol Matches (2) ===
  ...
```

## Performance

| Operation | Cold (no snapshot) | Warm (cached) |
|-----------|-------------------|---------------|
| `loct find` | ~15 s | ~0.3 s |
| `loct slice` | ~15 s | ~0.2 s |
| `loct impact` | ~15 s | ~0.2 s |
| `loct health` | ~20 s | ~0.5 s |
| `loct context` | ~20 s | ~0.5 s |
| `loct prism` | ~25 s | ~0.6 s |

The snapshot is automatically created on first query and reused for subsequent
queries until the underlying tree changes (git HEAD or worktree dirty signature
shift).

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.` with AI Agents by VetCoders (c)2024-2026 LibraxisAI
