# Installation Guide

Complete step-by-step guide for installing the Loctree plugin for Claude Code and Codex.

The plugin ships **no native binaries**. It wires three external tools that must be on
`PATH`: `loct` (CLI), `loctree-mcp` (MCP server), and `loctree-lsp` (LSP daemon, optional but recommended for live JS/TS/TSX).

## Prerequisites

- **Claude Code v1.0+** ([claude.ai/code](https://claude.ai/code)) or any Codex-compatible host
- **jq** — JSON processor used by the bash hooks
- **bash** — hooks are bash-portable; on Windows use Git Bash or WSL until `hooks/run-hook.cmd` is wired in 0.3.0
- **macOS or Linux** (Windows partial — see Known Limitations in [`../CHANGELOG.md`](../CHANGELOG.md))

## Step 1: Install the loctree toolchain

### Option A (recommended) — signed bundle

```bash
curl -fsSL https://loct.io/install.sh | bash
```

Ships `loct`, `loctree`, `loctree-mcp`, `aicx`, `aicx-mcp` as prebuilt binaries
into `~/.local/bin` (or `~/bin` on Linux when present).

`loctree-lsp` ships separately on npm:

```bash
npm install -g @loctree/loctree-lsp
```

### Option B — per-binary install

```bash
# npm
npm install -g @loctree/loct
npm install -g @loctree/loctree-mcp
npm install -g @loctree/loctree-lsp

# Homebrew (CLI + MCP, no LSP yet)
brew install loctree/cli/loct
brew install loctree/mcp/loct-mcp

# Cargo (build from source)
cargo install loctree
cargo install loctree-mcp
cargo install loctree-lsp
```

### Option C — build from source

```bash
git clone https://github.com/Loctree/loctree-suite.git
cd loctree-suite
make install   # builds loct, loctree-mcp, loctree-lsp into ~/.local/bin
```

### Verify

```bash
loct --version          # 0.10.3 or higher
loctree-mcp --version   # 0.10.3 or higher
loctree-lsp --version   # 0.10.3 or higher
jq --version            # 1.6 or higher
```

If any binary is missing from `PATH`, add the cargo / `~/.local/bin` directory to
your shell profile:

```bash
echo 'export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

## Step 2: Install the plugin

### Claude Code marketplace (preferred)

```text
/plugin marketplace add Loctree/loctree-plugin
/plugin install loctree
```

The plugin auto-wires:

- `.mcp.json` — declares `loctree-mcp` (stdio) and `loctree-lsp` (stdio, with `extensionToLanguage` map for JS/TS/TSX)
- `hooks/hooks.json` — registers five hooks under `SessionStart`, `PostToolUse`, `PreToolUse`
- `skills/` — 10 slash commands (orchestrator + 9 thin per-tool wrappers)
- `agents/` — 3 dispatchable agents (`structural-reviewer`, `pre-edit-context`, `refactor-impact-scout`)
- `commands/` — `/loctree:health` shortcut

### Manual install from a checkout

```bash
git clone https://github.com/Loctree/loctree-plugin.git ~/loctree-plugin
ln -s ~/loctree-plugin ~/.claude/plugins/loctree
```

(Exact plugin directory depends on your Claude Code version — see your host's plugin docs.)

### Codex install

The plugin emits a `codex/` directory with agent definitions, skill mirrors, and hook
stubs that Codex consumes natively. Point your Codex config at it:

```bash
ln -s /path/to/loctree-plugin/codex/AGENTS.md ~/.codex/loctree-AGENTS.md
ln -s /path/to/loctree-plugin/codex/skills    ~/.codex/loctree-skills
```

For Codex hosts that wire MCP, add to `~/.codex/config.toml`:

```toml
[mcp_servers.loctree-mcp]
command = "loctree-mcp"

[mcp_servers.loctree-lsp]
command = "loctree-lsp"
```

## Step 3: Snapshot warm-up (optional)

Loctree **automatically creates a snapshot** on first MCP call or first CLI command.
Cold snapshot is ~15 s on a medium repo; warm calls are ~0.3 s.

To pre-warm before your first session:

```bash
cd /path/to/your/project
loct scan
ls -la .loctree/        # expect snapshot.json + index files
```

> The `.loctree/` directory is auto-generated and `.gitignore`'d by the plugin shim.

## Step 4: Restart Claude Code or Codex

Plugins are loaded at session start. After install, run `/clear` or restart the
host to pick up the new hooks and MCP wiring.

## Step 5: Verify

Open any source file inside a `.loctree`-indexed repo. The `SessionStart` hook
emits an Agent Context Pack as `additionalContext` on the first turn. Subsequent
`Read`, `Edit`, `Grep`, `Bash` calls trigger `PostToolUse` hooks that inject
structural context.

To inspect hook activity in real time:

```bash
tail -f ~/.claude/logs/loct-hook.log
```

You should see entries like:

```
==== CLAUDE: Grep ====
pattern: useAuth
---- LOCT CALL ----
ms: 287
cmd: loct find useAuth
```

## Troubleshooting

### "loct: command not found"

```bash
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
```

Add to `~/.zshrc` or `~/.bashrc` for persistence.

### Hooks aren't triggering

1. Check hooks are executable:
   ```bash
   chmod +x /path/to/loctree-plugin/hooks/loct-*.sh
   ```
2. Verify `${CLAUDE_PLUGIN_ROOT}` resolves correctly. With marketplace install this is automatic; with manual symlink make sure the symlink target is absolute.
3. Restart Claude Code or run `/clear`.

### First call is slow (~15 s)

Normal. Loctree scans the codebase and creates `.loctree/`. Subsequent calls are
~0.3 s. Pre-warm with `loct scan` if you want to avoid the first-call latency.

### Cold-start LSP returns `-32001`

The LSP `initialize` is non-blocking; snapshot loads in the background. Retry the
request after a few seconds, or trust the `loct` CLI fallback in agents.

### `extensionToLanguage` looks like dead config

Claude Code does not yet parse this field; Codex hosts that wire LSP-via-MCP do.
Forward-compatible scaffolding — until Claude Code adopts the convention,
`loctree-lsp` is invoked with default args and routes by working directory.

### Windows host

Bash hooks need Git Bash or WSL on `PATH`. The `hooks/run-hook.cmd` polyglot
wrapper exists for 0.3.0 wiring; not yet active in `hooks.json`.

## Next steps

- [Quick Start](./QUICK_START.md) — 5-minute tutorial
- [Architecture](./ARCHITECTURE.md) — full data flow with MCP + LSP + hooks
- [Hooks reference](./HOOKS.md) — per-hook detail with version history
- [FAQ](./FAQ.md) — common questions

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.` with AI Agents by VetCoders (c)2024-2026 LibraxisAI
