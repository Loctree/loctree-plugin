# Codex hook stubs

Codex does not have native event-hook wiring equivalent to Claude Code's `PreToolUse` / `PostToolUse` / `SessionStart`. The hook scripts under `../../hooks/*.sh` are bash-portable and assume a Claude Code-shaped JSON input on stdin (`tool_name`, `tool_input.*`, `session_cwd`, etc.).

To consume them in codex sessions, wire them via your codex config or a session prelude script. Two patterns:

## Pattern 1 — manual session prelude

Add to `~/.codex/prelude.sh`:

```bash
#!/usr/bin/env bash
# Inject loct context at session start
PLUGIN_ROOT="/path/to/loctree-suite/loctree-plugin"
bash "${PLUGIN_ROOT}/hooks/loct-context-card.sh"
```

This fires once per codex session and emits the Agent Context Pack to stdout (which codex injects as additional context).

## Pattern 2 — codex post-tool wrapper

If your codex runtime supports post-tool callbacks, wire `loct-grep-augment.sh` / `loct-edit-warning.sh` / `loct-read-context.sh` similarly. The scripts:

- Read JSON on stdin (use a shim if your codex emits a different shape)
- Emit JSON on stdout with `hookSpecificOutput.additionalContext`
- Log to `~/.claude/logs/loct-*.log` by default (override via `LOCT_HOOK_LOG_FILE` env var)

## Shim required for non-Claude-Code hosts

If your codex runtime emits a different JSON shape on stdin, write a small shim:

```bash
# e.g. ~/.codex/loct-shim.sh
echo "{\"tool_name\": \"$1\", \"tool_input\": {\"file_path\": \"$2\"}}" | bash "${PLUGIN_ROOT}/hooks/loct-edit-warning.sh"
```

## v0.1.0 status

Hooks are **Claude Code-primary, codex-secondary**. v0.1.0 ships them as bash-portable scripts; codex wiring is operator's responsibility per host. v0.2.0 may ship dedicated codex shims.

## Reference

- Hook source: `../../hooks/*.sh`
- Hook config (Claude Code): `../../hooks/hooks.json`
