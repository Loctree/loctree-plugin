# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Loctree Plugin is a Claude Code integration that augments search results with semantic code intelligence. It uses PostToolUse hooks to automatically inject AST-based context (symbol definitions, dependency graphs, dead code status) alongside grep results. No manual commands required — just search normally.

**Core Components:**
- `hooks/*.sh` — Bash scripts triggered by Claude Code's PostToolUse events
- `claude/skills/loctree/` — Skill definition for explicit loctree invocation
- `.claude-plugin/` — Plugin manifest for Claude Code marketplace

## Development Commands

```bash
# Quick install (for users)
curl -fsSL https://raw.githubusercontent.com/VetCoders/loctree-plugin/main/install.sh | bash

# Verify installation works
bash scripts/verify-install.sh

# Watch hook activity in real-time
tail -f ~/.claude/logs/loct-hook.log

# Test loctree CLI directly
loct --for-ai                    # Codebase overview
loct find <symbol>               # Symbol search
loct slice <file>                # File dependencies
loct impact <file>               # What breaks if this changes?
loct health                      # Dead code, cycles, duplicates
```

## Architecture

```
Hook Flow:
  User searches → Grep/Bash tool → PostToolUse hook fires →
  loct-grep-augment.sh → loct find → additionalContext injected →
  Claude receives augmented results
```

**Three hooks, one purpose:**

| Hook | Trigger | Action |
|------|---------|--------|
| `loct-grep-augment.sh` | Grep, Bash (rg/grep) | Symbol search + semantic matches |
| `loct-read-context.sh` | Read (source files) | Slice + impact analysis |
| `loct-edit-warning.sh` | Edit | Warns if 10+ consumers affected |

**Pattern Detection in grep hook:**
- PascalCase/camelCase/snake_case → `loct find`
- `foo|bar` alternation → multi-query search
- `dead|unused|orphan` → `loct health`
- File paths → `loct slice` + `loct impact`

## Key Implementation Details

- Output capped at **32KB** to prevent context overflow
- First query triggers snapshot creation (~15s cold), subsequent queries use cache (~0.3s warm)
- Hooks only activate for source extensions: `.ts`, `.tsx`, `.js`, `.jsx`, `.rs`, `.py`, `.vue`, `.svelte`
- Hooks skip: node_modules, dist, .git directories
- All hook output logged to `~/.claude/logs/loct-hook.log`

## Hook Development

Hooks receive JSON on stdin and must output JSON to stdout:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "Context string shown to Claude..."
  }
}
```

**Input format** (from Claude Code):
```json
{
  "hook_event_name": "PostToolUse",
  "tool_name": "Grep",
  "tool_input": { "pattern": "useAuth", "path": "src/" },
  "tool_response": { "numFiles": 5 },
  "session_cwd": "/path/to/project"
}
```

## Prerequisites

- loctree CLI v0.8.0+ (`cargo install loctree` or `brew install loctree`)
- jq (JSON processor)
- Claude Code v1.0.0+

---

*Created by M&K (c)2026 VetCoders*
