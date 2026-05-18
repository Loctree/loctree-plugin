# Changelog

All notable changes to the `loctree` Claude Code plugin are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) ·
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

_Nothing yet._

## [0.2.0] — 2026-05-18

Plugin aligned with `loctree-suite` 0.10.3 — prism polarization gate, LSP capability surface
expansion, and publication-readiness scaffolding for marketplace and release.

### Added

- **`prism` MCP tool** — ninth canonical tool, scores conceptual smear across two or more
  task framings on the 0..15 rubric (`loctree.prism.v1`) consumed by `vc-polarize` runner.
  Skill `skills/loctree-prism/SKILL.md` documents the abort/memo/pass/doctrine band-action
  contract.
- **Orchestrator awareness of `prism`** — `skills/loctree/SKILL.md` adds the `prism`
  routing row and lists it under `allowed-tools`.
- **`docs/MARKETPLACE_LISTING.md`** — marketplace copy analogous to the `vibecrafted`
  framework listing. Single source of truth for AI-directory submissions.
- **`docs/RELEASE_KICKOFF.md`** — pre-release operator sheet covering repo truth, installer
  truth, asset truth, marketplace order, and release-report contract.
- **Five hooks wired in `hooks.json`** — `loct-context-card.sh` (SessionStart, 30-min TTL
  cache keyed on `cwd + HEAD + dirty signature`), `loct-grep-augment.sh`
  (PostToolUse Grep|Bash, 9-strategy router), `loct-edit-warning.sh` (PostToolUse Edit,
  hub-warning at ≥10 importers), `loct-read-context.sh` (PostToolUse Read),
  `loct-smart-suggest.sh` (PreToolUse Bash, hint-only stderr).
- **`hooks/run-hook.cmd`** — Windows polyglot wrapper landed; wiring in `hooks.json`
  tracked for 0.3.0.
- **Codex parity scaffolding** — `codex/AGENTS.md` updated to nine MCP tools, slash-command
  table refreshed.

### Changed

- **`.claude-plugin/marketplace.json`** — bumped to 0.2.0, description rewritten to surface
  the 9-tool canonical surface + LSP + prism, tag set extended with `lsp`, `tree-sitter`,
  `prism`, `vc-polarize`, `perception`, `vibecrafted`.
- **`.claude-plugin/plugin.json`** — version aligned at 0.2.0; description already
  documented the dual MCP + LSP architecture, no rewrite needed.
- **`README.md`** — "canonical 8 tools" → "canonical 9 tools", version pin 0.9.5 → 0.10.3
  across CLI / MCP / LSP, bundle-gap note refreshed for 0.10.3, distribution-doc index added.
- **`codex/AGENTS.md`** — "eight tools" → "nine tools", slash-command table adds
  `/loctree:prism`.
- **`docs/CHANGELOG.md`** — synced with root changelog; no longer drifts from canonical.
- **`docs/INSTALLATION.md`** — modernized: bundled installer (`curl loct.io/install.sh`),
  MCP + LSP via `.mcp.json`, version pins to 0.10.3+, removed legacy `cargo install` first-
  line bias.

### Fixed

- **SessionStart context-card cache keys** now include the repo path, git `HEAD`, and
  tracked dirty state, preventing stale ContextPacks from being reused after branch
  switches, rebases, or local edits. (Originally tracked under `[Unreleased]` in 0.1.0
  changelog; promoted to 0.2.0.)

### Doctrine

Three axioms still enforced end-to-end:

1. **Perception over memory** — read the snapshot, not training data.
2. **Intentions retrieval over RAG** — find the *why* of past decisions before re-deciding.
3. **Ground truth over intuition** — run the gates; `cargo test` before claiming "tests pass".

`prism` extends the doctrine: **no polarize without prism evidence**. The five-axis
rubric (spread, runtime_centrality, authority_diversity, drift_risk, closure_evidence)
gives `vc-polarize` the structural ground truth it needs to choose abort, memo, pass,
or doctrine.

### Known limitations

- Live tree-sitter (via `loctree-lsp`) covers JS/JSX/TS/TSX/CTS/MTS only. All other
  languages (Rust/Python/Shell/Make/Astro/Svelte/Vue/Zig/CSS/…) served via snapshot
  through `loctree-mcp` — still polyglot, just not live-buffer-aware.
- `loctree-lsp` has no socket transport; each Claude Code session spawns its own daemon.
  Cold-start synchronously loads snapshot — first custom request after `initialize` may
  return `-32001` until ready.
- `extensionToLanguage` in `.mcp.json` is parsed by Codex hosts and silently ignored by
  Claude Code today. Forward-compat scaffolding.
- Windows host support is partial — bash-only hooks; `run-hook.cmd` polyglot wrapper
  exists but is not yet wired through `hooks.json`. WSL or Git Bash recommended.

### Authorship

Plugin 0.2.0 authored by `claude` (Opus 4.7 1M) at the operator's direction during
`vc-workflow` run `wflw-012630-84383`. Underlying perception layer (5 hooks) authored
by `claude` over multiple prior sessions and curated by the operator at
`~/.claude/hooks/`. Canonical 27→9 MCP polarization (prism gate) authored by
`claude/vc-agents`. LSP CLI flags (`--version`/`--help`/`--capabilities`) authored by
`codex` in run `polr-183603-83092`.

`Authored-By: claude <agents@vetcoders.io>`

## [0.1.0] — 2026-05-08

First ship. Plugin packages the canonical 27→8 polarized loctree MCP surface plus the
operator's curated perception layer (5 hook scripts originally maintained in
`~/.claude/hooks/`) into a redistributable Claude Code plugin with first-class Codex
parity.

### Added

- **MCP wiring** (`.mcp.json`) — declares both `loctree-mcp` (stdio, polyglot snapshot
  via canonical 8 tools: `context`, `repo-view`, `slice`, `find`, `impact`, `tree`,
  `focus`, `follow`) and `loctree-lsp` (stdio, live tree-sitter for JS/TS/TSX) with
  `extensionToLanguage` mapping.
- **9 skills** under `skills/` — orchestrator (`loctree`) plus 8 thin slash-command
  wrappers (`loctree-context`, `loctree-slice`, `loctree-impact`, `loctree-find`,
  `loctree-focus`, `loctree-follow`, `loctree-repo-view`, `loctree-tree`).
- **3 agents** under `agents/` — `structural-reviewer`, `pre-edit-context`,
  `refactor-impact-scout`. All `model: inherit`, scoped tool sets.
- **5 hooks** ported with `${CLAUDE_PLUGIN_ROOT}` portability.
- **Codex parity** (`codex/AGENTS.md` + skill mirrors + hook stubs).
- **MIT License** + `.gitignore` covering `.env*`, `.loctree/`, `.cache/`,
  `.claude/*.local.md`.

### Doctrine

Three axioms enforced end-to-end:

1. **Perception over memory** — read the snapshot, not training data.
2. **Intentions retrieval over RAG** — find the *why* of past decisions before re-deciding.
3. **Ground truth over intuition** — run the gates; `cargo test` before claiming "tests pass".

`Authored-By: claude <agents@vetcoders.io>` for the first commit on this surface.

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.`
