---
name: loctree-find
description: Search for symbols, importers, files containing a symbol, semantic tag matches, or hub crowd patterns. Use BEFORE creating a new symbol, BEFORE grep on a code-shaped pattern, when locating definition sites, or when checking if something is dead. Triggers on phrases "find this symbol", "where is X defined", "who imports", "before creating", "is this used anywhere", "/loctree:find", "search for symbol", "loct find".
argument-hint: "<pattern> [mode: symbols|who-imports|where-symbol|tagmap|crowd]"
allowed-tools:
  - mcp__loctree-mcp__find
---

# /loctree:find — symbol-aware search

Call `mcp__loctree-mcp__find` with `$ARGUMENTS`. Five modes:

| Mode | Purpose | Example |
|---|---|---|
| `symbols` (default) | Match by symbol name (PascalCase, camelCase, snake_case, etc.) — definition + usages | `find loadConfig` |
| `who-imports` | Files importing a given file | `find src/auth.ts mode:who-imports` |
| `where-symbol` | Files defining symbols matching a pattern | `find loadConfig mode:where-symbol` |
| `tagmap` | Files matching idiom tags (`runtime_role:dispatch`, etc.) | `find runtime_role:dispatch mode:tagmap` |
| `crowd` | Hubs with high fan-in over a configurable threshold | `find . mode:crowd threshold:15` |

## Mode selection heuristic

When user says:

- "where is X defined" → `mode:where-symbol`
- "who imports Y" / "what depends on Y.ts" → `mode:who-imports`
- "show me dispatchers" / "find handlers" / "tagged X" → `mode:tagmap`
- "find hubs" / "high fan-in" / "crowded modules" → `mode:crowd`
- bare symbol name or PascalCase / camelCase / snake_case → `mode:symbols` (default)

## Why this replaces grep for code search

Grep matches text. `find` matches **symbols** with awareness of:

- Language-specific symbol grammar (Rust modules vs JS exports vs Python defs)
- Definition vs usage distinction
- Re-export chains and barrel files
- Tree-sitter-derived semantic tags (`runtime_role:*`, `framework:*`)

Grep can't distinguish a definition from a 50-character substring inside a comment. `find` can.

## Reporting

For symbol matches:

1. **Definition sites** — file:line for each definition, with kind (function/struct/component/etc.)
2. **Usage sites** — count + top 5 by file
3. **Verdict**: `defined and used` / `defined but unused (dead)` / `referenced but undefined (typo or forgotten import)` / `multiple definitions (twins)`

For `crowd`:

1. Top hubs sorted by importer count
2. Recommend `/loctree:slice <hub>` and `/loctree:impact <hub>` before edits to any of them

## Pair with

- `/loctree:slice <result-file>` — after finding a symbol, get the file's full neighborhood
- `/loctree:follow scope:dead` — confirm "defined but unused" is genuine dead code, not lazy-loaded / dynamically-imported

## Anti-patterns

- Using `grep` for symbol queries when `find` handles them better. Default to `find`.
- Searching for substrings in random text — that's grep territory, but `find` will fall back to fuzzy matching if no symbol match found.
- Over-broad `mode:crowd` calls without threshold — defaults are sane (≥10 importers), but tune for very small or very large repos.
