---
name: health
description: Run codebase health analysis via loctree — dead exports, circular dependencies, duplicate exports, hotspots, and overall health score. Invoke with `/loctree:health`.
allowed-tools:
  - Bash
  - mcp__loctree-mcp__follow
  - mcp__loctree-mcp__find
  - mcp__loctree-mcp__impact
---

# /loctree:health — codebase health check

Run a comprehensive health analysis of the current project.

## Preferred path — MCP

If the `loctree-mcp` server is wired (it is, by default, via `.mcp.json`):

```jsonc
{ "tool": "follow", "scope": "all", "limit": 10 }
```

`follow scope:all` is the omnibus signal pass — returns the top 3 from each of
`dead`, `cycles`, `twins`, and `hotspots` in one call.

For a deeper pass per signal:

```jsonc
{ "tool": "follow", "scope": "dead",   "limit": 50 }
{ "tool": "follow", "scope": "cycles", "limit": 50 }
{ "tool": "follow", "scope": "twins",  "limit": 50 }
{ "tool": "follow", "scope": "hotspots" }
```

## Fallback path — CLI

If MCP is not available:

```bash
loct health
loct health --json   # machine-readable
```

## Reporting

After receiving the result, summarize for the user:

1. **Health score** if `loct health` reported one (0..100). Otherwise summarize coarse signals (dead %, cycle count, twin count, hotspot count).
2. **HIGH-severity findings first** — every cycle is a finding; every twin is a finding; dead-export clusters >5 files are a finding.
3. **Per finding** — emit `file:line` citation and a one-line actionable recommendation.
4. **Quick wins** — list any dead symbols safe to remove (run `mcp__loctree-mcp__impact` per candidate to confirm zero transitive consumers before recommending `git rm`).

## Authority

Health results carry `loctree_derived` (analyzer inference). The use-graph counts
`pub use` re-exports as live (known limitation) — before recommending deletion of a
"dead" symbol, verify via `impact` that the transitive consumer count is genuinely
zero.

## Example output

```
Codebase Health Report
======================

Health Score: 78/100

Findings (severity sorted):
- (P1) Cycle: src/a.ts → src/b.ts → src/c.ts → src/a.ts
       Break the lowest-cohesion edge: src/b.ts → src/c.ts. Move shared
       types to src/types/shared.ts.
- (P2) Twins: 2 definitions of `loadConfig`
       src/config/loader.ts:15 and src/legacy/config.ts:42.
       Recommendation: keep loader.ts, deprecate legacy with re-export shim.
- (P3) Dead: 3 candidate dead exports
       src/utils/deprecated.ts:oldHelper (zero consumers, zero re-exports)
       src/api/legacy.ts:LegacyClient (zero consumers, zero re-exports)
       Run /loctree:impact per file to confirm before git rm.

Quick wins:
- git rm src/utils/deprecated.ts (saves 45 LOC, impact confirmed zero)
- Break cycle at src/b.ts → src/c.ts (extract shared types)
```

## Pair with

- After `dead` candidates surface → `/loctree:impact <file>` per candidate before `git rm`
- After `cycles` surface → `/loctree:slice` on the proposed break-edge file
- After `twins` surface → `/loctree:find <name> mode:where-symbol` to confirm definition sites

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.`
