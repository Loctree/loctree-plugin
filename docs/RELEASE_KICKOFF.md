# Release Kickoff — loctree plugin

This is the pre-release operator sheet for the `loctree` Claude Code / Codex plugin.

Rule zero: do not let the repo, the `loctree-suite` workspace, the `.mcp.json`
wiring, the marketplace copy, and the published bundle disagree about what the
product is.

## One-line truth

- **Product:** `loctree` — Claude Code plugin
- **Promise:** Structural perception for AI agents. Rust-analyzer for the model.
- **Primary CTA (Claude Code):** `/plugin marketplace add Loctree/loctree-plugin && /plugin install loctree`
- **Primary CTA (toolchain):** `curl -fsSL https://loct.io/install.sh | bash`
- **Secondary CTA (LSP):** `npm install -g @loctree/loctree-lsp`
- **Human front door:** marketplace install + signed bundle script
- **Automation path:** per-binary `cargo install` / `npm install` / `brew install`
- **Codex path:** symlink `codex/` into `~/.codex/`, plus `mcp_servers` entries in `config.toml`

## Positioning guardrails

- Do **not** pitch `loctree` as a code generator. It is the perception layer agents read *before* they generate.
- Do **not** pitch it as a replacement for grep. It is the semantic layer agents reach for *instead of* grep when the question is structural ("where is X defined", "what breaks if I remove Y", "is this a hub").
- Do pitch it as the **default perception layer** for any AI-driven coding host. Same role as rust-analyzer in IDEs, but for the model rather than the human.
- Adjacent tools (Cursor, Windsurf, Cline, Devin, Lovable, Bolt) generate code. `loctree` answers the structural questions those agents ask between generations.

## Kickoff checklist

### 1. Repo truth

Run the pre-release gates from this repo:

```bash
# Validate plugin manifest
jq . .claude-plugin/plugin.json
jq . .claude-plugin/marketplace.json
jq . .mcp.json
jq . hooks/hooks.json

# Verify every hook is executable
ls -la hooks/loct-*.sh

# Verify all 10 skills load
find skills -name 'SKILL.md' | wc -l        # expect 10 (orchestrator + 9 wrappers)

# Verify codex parity files exist
test -f codex/AGENTS.md && \
test -f codex/skills/loctree/SKILL.md && \
test -f codex/hooks/README.md && \
echo "codex parity ok"

# Lint markdown (optional)
markdownlint -c .markdownlint.json README.md docs/ CHANGELOG.md || true
```

If `loctree-suite` is also being released this cycle, run that workspace's gates
before publishing the plugin — the plugin pins binary versions and a stale pin
breaks first-install UX:

```bash
cd ../loctree-suite
make check
cargo test --workspace
```

### 2. Version truth

Three files declare the plugin version. They must agree on the same line. Quick check:

```bash
grep -E '"version"\s*:\s*"' \
  .claude-plugin/plugin.json \
  .claude-plugin/marketplace.json
grep -E '## \[0\.[0-9]' CHANGELOG.md | head -1
```

The README's `## Version` section and the root `CHANGELOG.md` top-of-file entry
must match the manifests. If any diverges, **stop the release** and reconcile —
divergent versions cause confused users and stale marketplace cards.

### 3. Installer truth

Confirm every install path keeps the same contract:

- `/plugin install loctree` works end-to-end on a fresh Claude Code session
- `curl -fsSL https://loct.io/install.sh | bash` lands `loct`, `loctree`, `loctree-mcp`, `aicx`, `aicx-mcp` on `PATH`
- `npm install -g @loctree/loctree-lsp` lands `loctree-lsp` on `PATH`
- `cargo install loctree loctree-mcp loctree-lsp` builds from source successfully
- Verification step (`loct --version`, `loctree-mcp --version`, `loctree-lsp --version`) succeeds on a clean macOS 14+ and Ubuntu 24.04+ host
- On the same host, `SessionStart` hook emits a non-empty Agent Context Pack for any `.loctree`-indexed repo

### 4. Doc truth

Treat these documents as the public surface. Any drift here is a release blocker:

- `README.md` — first-touch overview, version pinning, doctrine
- `docs/MARKETPLACE_LISTING.md` — marketplace copy, registry metadata
- `docs/RELEASE_KICKOFF.md` — this file
- `docs/INSTALLATION.md` — every install path, every verification step
- `docs/QUICK_START.md` — 5-minute tutorial
- `docs/ARCHITECTURE.md` — full data flow (MCP + LSP + hooks layers)
- `docs/HOOKS.md` — per-hook reference with cache keys, thresholds, env vars
- `docs/FAQ.md` — common questions
- `CHANGELOG.md` (root) — release notes
- `docs/CHANGELOG.md` — mirror pointer

Minimum drift check before launch:

```bash
# Plugin version must match manifests
grep -E '^## \[0\.' CHANGELOG.md | head -1

# README must not advertise outdated tool count
! grep -E 'canonical 8 tools|eight canonical tools' README.md codex/AGENTS.md docs/

# Doctrine must mention all four axioms (perception, intentions, ground truth, prism)
grep -c 'prism' README.md docs/MARKETPLACE_LISTING.md CHANGELOG.md
```

### 5. Asset truth

Capture and store these before submission day:

- Marketplace card screenshot (`/plugin install loctree` flow)
- SessionStart context-card screenshot from a real repo
- Grep-augment hook output screenshot (showing structural context injected after a grep call)
- Edit-warning hook output screenshot (hub file at ≥10 importers)
- `/loctree:prism` output showing a band-action verdict
- One short walkthrough video of cold-start orientation on an unfamiliar repo

### 6. Marketplace order

For broader distribution beyond the Claude Code marketplace, submit in this order:

1. Claude Code Marketplace (canonical)
2. There's An AI For That
3. Future Tools
4. Toolify
5. TopAI.tools
6. Uneed (softer rehearsal launch)
7. Product Hunt (only after the above land cleanly)

### 7. Product Hunt day (only when ready)

Do **not** schedule Product Hunt until:

- The maker posting account has Product Hunt post access
- The founder comment is prewritten
- The marketplace listing is live and confirmed installable on at least three different Claude Code hosts
- At least one external user has cold-installed the plugin from the marketplace, run a session, and provided a clean walkthrough screenshot
- Someone is available to answer comments for the full launch window

## Release report contract

Every release run produces a report under
`$VIBECRAFTED_ROOT/.vibecrafted/artifacts/Loctree/loctree-plugin/<YYYY_MMDD>/reports/`
that follows the default `vc-release` template. The four mandatory sections —
security gate, exposed surface inventory, deployment mode decision, and post-release
install smoke from the published artifact — are non-negotiable. A release without
all four sections populated is **blocked, not "almost done."**

For this plugin specifically:

- **Security gate:** `make semgrep` from `loctree-suite` workspace covers the binaries; the plugin itself has no compiled surface, but the bash hooks must pass `shellcheck` clean.
- **Exposed surface inventory:** every public CTA (marketplace, curl, npm, cargo, brew) and every wired hook event.
- **Deployment mode decision:** marketplace push only, or marketplace + tagged GitHub release + npm publish + crates publish if the underlying toolchain version also moved.
- **Post-release install smoke:** install the plugin fresh on a clean Claude Code host, run `SessionStart` hook against a known `.loctree`-indexed repo, confirm Agent Context Pack renders.

## Supporting docs

- [README](../README.md)
- [Quick Start](./QUICK_START.md)
- [Marketplace Listing](./MARKETPLACE_LISTING.md)
- [Installation Guide](./INSTALLATION.md)
- [Architecture](./ARCHITECTURE.md)
- [Hooks Reference](./HOOKS.md)
- [FAQ](./FAQ.md)

---

`//𝚟𝚒𝚋𝚎𝚌𝚛𝚊𝚏𝚝𝚎𝚍.`
