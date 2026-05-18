<!-- loctree-doctrine: v1 -->
## **LOCTREE + AICX + VIBECRAFTED — ZŁOTE RUNO**

> **Loctree first, brak doubt. Grep = potwierdzony hak.**

Strukturalna percepcja PRZED każdym sięgnięciem po `grep`/`awk`/`sed`/
`find`/`Read+offset`. Plus aicx jako historia intencji, vibecrafted jako
dyscyplina dowodu. Trio jest kanonem.

**Reguła operacyjna:**

- Pierwszy ruch przy każdym strukturalnym pytaniu (kto importuje X,
  gdzie żyje symbol Y, co pęknie po edycji Z, blast radius, struktura
  katalogu A) → `loctree-mcp` tool (`context` / `slice` / `impact` /
  `find` / `focus` / `follow`).
- Każde sięgnięcie po `grep`/`awk`/`sed`/`find` na rzeczy która
  **powinna być** loctree-side = **hak**. Zapisz wpis do backlogu
  (`cuts/loctree-haki.md` per-repo albo operator-managed global).
- "Doubt" w wyborze tool = anti-pattern. Albo loctree to znajdzie,
  albo nie umie i wtedy hak + fallback.
- Sfabrykowane doctriny ("CodeScribe grep-first", "szybciej grepem",
  "loctree pewnie nie ma") = halucynacja klasy `cutoffflu`. Zakaz.
- `loctree-mcp` niedostępne? Użyj `loct` cli, ale napisz 'haka'
   sygnalizującego ten problem.

**Lokalizacja backloga "Loctree fail":**

- Pisz **na końcu** pliku ~/.vibecrafted/loctree/loctree-fail.md
- Nie twórz na nowo, nie nadpisuj - to plik przeznaczony do appendowania. 
- Nie musisz czytać istniejących wpisów. Jeśli Twój hak jest zgłoszony
  kolejny raz to sygnał o jego trafności, a nie powielanie.

**Dlaczego:** Vista (duet weterynarzy × AI agents) to istniejący proof.
Loctree perfection skaluje ten model do każdego foundera nieprogramisty
bez milionów. Continuous backlog closure = warunek wiarygodności tej tezy.

<!-- /loctree-doctrine -->

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Loctree Plugin is a Claude Code integration that augments search results with semantic code intelligence. It uses PostToolUse hooks to automatically inject AST-based context (symbol definitions, dependency graphs, dead code status) alongside grep results. No manual commands required — just search normally.

**Core Components:**
- `.mcp.json` — MCP server integration (loctree-mcp) for explicit tool access
- `hooks/*.sh` — Bash scripts triggered by Claude Code's PostToolUse events
- `skills/loctree/` — Universal skill (MCP + CLI + hooks)
- `claude/skills/loctree/` — Claude-specific skill with hook augmentation detail
- `codex/skills/loctree/` — Codex-specific skill (CLI-focused, no hooks)
- `commands/` — Slash commands (/loctree:health)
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
Two Integration Layers:

  Layer 1 — MCP (explicit, deep):
    Agent calls → loctree-mcp server → repo-view/slice/find/impact/focus/tree/follow
    → Structured response → Agent receives full structural data

  Layer 2 — Hooks (automatic, zero friction):
    User searches → Grep/Bash/Read/Edit tool → PostToolUse hook fires →
    loct CLI → additionalContext injected → Agent receives augmented results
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
- loctree-mcp (optional, recommended: `cargo install loctree-mcp`)
- jq (JSON processor)
- Claude Code v1.0.0+

---

*Created by M&K (c)2026 VetCoders*
