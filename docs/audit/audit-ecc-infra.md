# ECC infrastructure audit: hooks, commands, adapters, CI, licensing, footprint

Target: Everything Claude Code (ECC) v2.2.3, shallow clone at `src/ecc` (HEAD `4adeee6`, 2026-11-19, `git rev-parse --is-shallow-repository` = true). Read-only static review. Nothing was executed or installed.
Scope: everything except skill, agent and rule *content*, which other audits cover.

All paths below are relative to `src/ecc/`.

---

## 0. Executive summary

| Area | Verdict | One-liner |
|---|---|---|
| Hook runtime (`hooks/hooks.json` + `scripts/hooks/`, ~17.7k LOC) | **Reject as a bundle; adapt 4–5 hooks** | 29 top-level registrations fan out to ~47 behaviours. Default `standard` profile logs all tool I/O, injects LLM-generated "instincts" and session summaries at SessionStart, spawns hidden `claude -p` calls, denies the first edit of every file (GateGuard), and rewrites dev-server commands. Hard to audit, heavy per call. |
| Good hooks worth porting | **Adapt** | `block-no-verify`, `config-protection`, `doc-file-warning` idea, `stop-format-typecheck` (batched at Stop), the hooks.metadata sidecar with fingerprints, ID/profile/disable flags (`ECC_DISABLED_HOOKS`, `ECC_HOOK_PROFILE`). |
| Continuous learning (observe → haiku observer → instincts → SessionStart injection) | **Reject** | A self-modifying prompt loop. Untrusted tool output can turn into persistent always-on instructions. Also supports remote `instinct-import` from any https URL. |
| `commands/` (99) | **Reject most; a few as patterns** | 22 language triplets are thin wrappers over agents and skills. 13 commands share a name with a skill. Several overlapping planning and PR families. 5 `multi-*` need an unpinned third-party `npx ccg-workflow`. |
| Multi-vendor portability | **Anti-pattern with two good exceptions** | 24 vendor dot-dirs, zero symlinks. Vendor skill copies are hand-maintained and drifted: `.kiro/skills` 43/43 differ (up to 942 diff lines), `.agents/skills` 41/49 differ, `.cursor/skills` 12/13 differ. Good: `pi/core` is generated (137/137 identical) with a written `CURATION.md`, and the Agent IR (`schemas/agent.schema.json` + `scripts/lib/agent-ir.js`). |
| Install manifests (`manifests/install-*.json` + schemas + install-state) | **Adapt the pattern** | Module/profile/target matrix with JSON Schemas, install-state tracking, idempotent uninstall. Over-scoped (17 targets, 50 modules). |
| Tests/CI | **No behavioural skill evals** | 646 test files: unit tests for scripts, structural and frontmatter validators, code-example compilation, a deterministic lexical routing eval. Nothing measures whether a skill changes model behaviour. |
| Licensing | **MIT, with exceptions** | Root MIT. 1 CC-BY-SA-4.0 skill (`osint-investigation`, share-alike, not reusable under MIT). 8 Apache-2.0 skills with no NOTICE file. 1 MIT third-party (Matt Pocock). Commercial sponsor hooks (Itô compute, ecc.tools, AgentShield). No telemetry phoning home found. |
| Footprint (full profile) | **Very heavy** | Up to ~1,600 files / ~11 MB before per-target filtering. Always-on listing of about 25k tokens of skill descriptions, ~3.8k agents, ~3.6k commands, ~5k common rules. 4–7 hook commands per PreToolUse, 2 per PostToolUse, 8 per Stop. |

---

## 1. Hooks

### 1.1 Architecture

- `hooks/hooks.json` (56 KB) is the Claude Code plugin hook graph. Every command is a **~1.5 KB inline `node -e` bootstrap** that resolves the ECC root. Order: `CLAUDE_PLUGIN_ROOT`, then `CLAUDE_CONFIG_DIR` or `~/.claude`, then `plugins/{ecc,everything-claude-code,…}`, then a scan of `~/.claude/plugins/cache/*/*`. At each candidate it **`require()`s `scripts/lib/resolve-ecc-root.js`**, then `scripts/hooks/plugin-hook-bootstrap.js`.
  - Risk: the hook loads and executes JS from the first directory that matches a name pattern under the user's plugin cache. Another plugin, or a stale cache dir named `ecc`/`everything-claude-code`, would be executed on **every tool call**. The same blob is copy-pasted 29× in `hooks.json`, 1× in `hooks/codex-hooks.json` and in `commands/auto-update.md`. That is duplication, not a shared module.
- `hooks/hooks.metadata.json` is a sidecar that carries `id`, `description` and a `fingerprint` (hash of matcher + command) per entry, aligned by index. `scripts/ci/validate-hooks.js` fails on drift. **Good pattern:** it keeps the harness-validated file clean and gives each hook stable IDs for install-state, uninstall and disable.
- Gating: `scripts/lib/hook-flags.js`. Default profile is `standard` (`minimal|standard|strict`). Global kill switch `ECC_HOOKS_ENABLED=0`, per-ID `ECC_DISABLED_HOOKS=a,b`, managed config `ecc/setup.json`. **Hooks with no `profiles` field default to `standard,strict`, so they are on by default.**
- Dispatchers: `pre-bash-dispatcher.js` → `bash-hook-dispatcher.js` (6 pre-Bash plus 4 post-Bash sub-hooks). `posttooluse-dispatcher.js` runs 8 sync and 4 async sub-hooks in-process. `run-with-flags.js` runs in-process when the script exports `run()`.
- Other vendor files: `hooks/codex-hooks.json` (SessionStart only), `hooks/qoder-hooks.json` (SessionStart only), `hooks/antigravity-hooks.json` (PreToolUse guardrails via `antigravity-hook-bridge.js`, which calls config-protection and Stop scripts; it fails closed with `deny` when the runtime can't be bound), `.cursor/hooks.json` and `scaffolds/cursor/hooks.json`, `.kiro/hooks`, `.opencode/plugins` (TS).
- `hooks/memory-persistence/` is documentation only, a "contract" JSON that points at the same scripts. `hooks/hermes/` holds two Python ports (`config-protection.py`, `check-console-log.py`) for the Hermes/OpenClaw targets.

### 1.2 Full hook inventory

Default profile is **standard**. Effects: R = reads, W = writes, X = spawns processes, N = network, CTX = injects text into model context, BLK = can block or deny.

| Event | Matcher | Hook ID (script) | Default? | What it does | Effects | Risk | Value |
|---|---|---|---|---|---|---|---|
| PreToolUse | Bash | `pre:bash:block-no-verify` (`block-no-verify.js`, 63 KB) | yes (all profiles) | Blocks `--no-verify`, `-c core.hooksPath=` and other git hook bypasses | BLK | Low | **High, adopt** |
| PreToolUse | Bash | `pre:bash:auto-tmux-dev` (`auto-tmux-dev.js`) | yes (no profile → standard) | **Rewrites** dev-server commands into `tmux kill-session …; tmux new-session -d …` (Windows: `start cmd /k`). Kills any existing tmux session named after cwd basename | X, modifies tool_input | Med (silent command rewrite, kills sessions) | Low |
| PreToolUse | Bash | `pre:bash:tmux-reminder` | strict | Suggests tmux for long commands | CTX | Low | Low |
| PreToolUse | Bash | `pre:bash:git-push-reminder` | strict | Reminder before push | CTX | Low | Low |
| PreToolUse | Bash | `pre:bash:commit-quality` (`pre-bash-commit-quality.js`) | strict | On `git commit`, lints staged files, checks message format, scans for console.log, debugger and secrets | X (`git diff --cached`, `git show`, linters), BLK | Low | Medium |
| PreToolUse | Bash, Edit/Write/MultiEdit/NotebookEdit, PowerShell | `*:gateguard-fact-force` (`gateguard-fact-force.js`, 105 KB + 11 `scripts/lib/gateguard-*`) | **yes (standard)** | **Denies the first edit of each file** and demands "facts" (importers, API, schema). Sensitive targets are always gated, also in subagents. Adapted from zunoworks/gateguard | BLK, CTX, W (state) | Low security risk, **high friction and token cost** | Questionable. Idea is interesting, should be opt-in |
| PreToolUse | Write | `pre:write:doc-file-warning` | yes | Warns on ad-hoc NOTES/TODO/SCRATCH .md files | CTX | Low | Medium (cheap) |
| PreToolUse | Edit\|Write | `pre:edit-write:suggest-compact` | yes | Counts tool calls, suggests `/compact` at about 50 | W (counter), CTX | Low | Low |
| PreToolUse + PostToolUse (async) | `.*` | `pre/post:observe:continuous-learning` (`observe-runner.js` → `skills/continuous-learning-v2/hooks/observe.sh`, 977 lines) | **yes (standard)** | Logs **every tool input and output** (regex-scrubbed for secrets) to `~/.local/share/ecc-homunculus/projects/<hash>/observations.jsonl`, 30-day retention. **Lazily starts a background observer** if `config.json observer.enabled` (shipped `false`) | X (bash, python), W, local data at rest | **High privacy** (full tool I/O at rest, regex scrubbing is best-effort) | Negative |
| PreToolUse + PostToolUse | Bash\|PowerShell\|Write\|Edit\|MultiEdit | `pre/post:governance-capture` | opt-in (`ECC_GOVERNANCE_CAPTURE=1`) | Detects secrets and policy events into a state-store table | W | Low | Low |
| PreToolUse | Write\|Edit\|MultiEdit | `pre:config-protection` | yes | Blocks edits to linter/formatter configs ("fix the code, not the config") | BLK | Low | **High, adopt (with an override)** |
| PreToolUse + PostToolUseFailure | `^mcp__` | `pre/post:mcp-health-check` (30 KB) | yes | Probes MCP server health. For stdio servers it **spawns the configured server command**, makes http(s) requests to URL servers, marks unhealthy servers and blocks calls. Reconnect shell commands are disabled unless set by env. Workspace `.claude.json` is treated as untrusted, home configs as trusted | X, N (to configured MCP servers), W (state), BLK | Med (extra process spawns, latency) | Low to medium |
| PreToolUse / UserPromptSubmit / PostToolUse / Stop | `.*` | `*:hookify-runtime` (29 KB) | yes (all profiles) | Evaluates project-local `.claude/hookify.*.local.md` rules (regex/contains to warn or block). Only **git-tracked** rule files. Regex runs in `vm` with a 25 ms timeout | R, X (`git ls-files`), CTX, BLK | Low-med: repo-controlled rules can inject CTX text (≤8000 chars) into the model, which is a prompt-injection channel from cloned repos | Medium (declarative guardrails are a good idea) |
| UserPromptSubmit | — | `user-prompt:context-gate` | advisory (inert) by default | At ≥90% context, in enforce mode, orders a checkpoint and restart | CTX | Low | Low |
| PreCompact | `.*` | `pre:compact` (`pre-compact.js`) | yes | Generates an **LLM summary via `claude -p` (haiku)** and writes it to the session `.tmp` file | X (hidden LLM call, cost), W | Med (hidden spend, transcript re-processed) | Low |
| SessionStart | `.*` | `session:start` (`session-start-bootstrap.js` → `session-start.js`, 30 KB) | **yes, opt-out via `ECC_SESSION_START_CONTEXT=off`** | **Injects up to 8,000 chars**: latest session summary for the repo, up to 6 "instincts" with confidence ≥0.7 from `homunculus/instincts/{personal,inherited}` (global and project), up to 6 learned-skill summaries from `~/.claude/skills/learned`, package-manager prompt | R, W (session lease), CTX | **High**: auto-generated, possibly poisoned text becomes standing instructions in every session | Low to negative |
| SessionStart | `.*` | `session-start:plan-canvas-sessions` | yes | Lists open Plan Canvas sessions | CTX | Low | Low |
| PostToolUse (sync) | Edit\|Write\|MultiEdit | `post:edit:design-quality-check` | yes | Generic-UI "drift" reminder on frontend edits | CTX | Low | Low |
| PostToolUse (sync) | Edit\|Write\|MultiEdit | `post:edit:accumulator` | yes | Records edited files for the Stop format/typecheck batch | W | Low | Medium (enables batching) |
| PostToolUse (sync) | Edit | `post:edit:console-warn` | yes | Warns on console.log | CTX | Low | Low |
| PostToolUse (sync) | `*` | `post:session-activity-tracker` | yes | Appends sanitized per-tool activity to `~/.claude/metrics/tool-usage.jsonl`, runs `git` | W, X | Low-med (data at rest) | Low |
| PostToolUse (sync) | `*` | `post:ecc-metrics-bridge` | yes (all) | Maintains a session aggregate in `os.tmpdir()/ecc-metrics-*.json` | W (predictable tmp path) | Low | Low |
| PostToolUse (sync) | `*` | `post:ecc-context-monitor` | yes | Injects warnings on context exhaustion, cost, scope creep, tool loops | CTX | Low | Medium (loop detection is useful) |
| PostToolUse (async) | Bash | `post:bash:command-log-audit` / `-cost` | yes (no profile → standard) | **Appends every Bash command** to `~/.claude/bash-commands.log` and `cost-tracker.log`, with JWT and secret redaction | W | Med (command history at rest) | Low |
| PostToolUse (async) | Bash | `post:bash:pr-created`, `post:bash:build-complete` | yes | Notices after `gh pr create` and builds | CTX | Low | Low |
| PostToolUse (async) | Edit\|Write\|MultiEdit | `post:quality-gate` | yes | Runs formatter or linter on the edited file when tooling exists | X | Low | Medium |
| PostToolUse (async) / PostToolUseFailure | Skill | `post:skill:track` | yes | Records Skill runs and failures in `~/.claude/state/skill-runs.jsonl` for the `skill-health` dashboard | W | Low | **Medium: a usage-telemetry idea worth keeping (local)** |
| Stop | `.*` | `stop:plan-canvas-pending` | yes (all) | Delivers pending browser feedback from the localhost canvas server | N (localhost http) | Low | Low |
| Stop | `.*` | `stop:format-typecheck` (timeout 300 s) | yes | Batches Biome/Prettier and `tsc --noEmit` over files edited this turn. Uses `npx` with `shell:true` | X | Low-med (`npx` can fetch packages if missing) | **High: good pattern (batch at Stop, not per edit)** |
| Stop | `.*` | `stop:check-console-log` | yes | Scans modified files for console.log | R | Low | Low |
| Stop | `.*` | `stop:session-end` (`session-end.js`) | yes (all) | Parses the transcript and writes `~/.claude/session-data/*-session.tmp`. **Every 50 messages or when context <20%, runs `claude --model haiku -p`** for a richer summary | X (hidden LLM), W | Med | Low to medium |
| Stop | `.*` | `stop:evaluate-session` | yes (all), **nudge opt-in** (`stop_nudge_opt_in`) | When opted in, returns `decision:block` with "evaluate for extractable patterns. Save learned skills to ~/.claude/skills/learned", which **forces the model to keep going and write new skills into its own config** | CTX, BLK, indirect W to agent config | **High when on** | Negative |
| Stop | `.*` | `stop:cost-tracker` | yes (all) | Sums transcript usage into `~/.claude/metrics/costs.jsonl` | W | Low | Medium (local cost visibility) |
| Stop | `.*` | `stop:desktop-notify` | yes | macOS `osascript` or WSL PowerShell notification with task summary | X | Low | Low (personal preference) |
| SessionEnd | `.*` | `session:end:marker` | yes (all) | Lifecycle marker | W | Low | Low |
| (not wired) | — | `insaits-security-monitor.py` + wrapper, `ecc-statusline.js`, `cursor-session-env.js`, `antigravity-hook-bridge.js` | — | Vendor-specific or optional | — | — | — |

### 1.3 Security themes

1. **Self-modifying context loop (continuous-learning-v2).** Pipeline: `observe.sh` logs tool I/O, including fetched web pages and file contents. `skills/continuous-learning-v2/agents/observer-loop.sh` runs `claude --model haiku --print --allowedTools "Read,Write"` with a prompt that says *"Do NOT ask for permission… you MUST write an instinct file"*. Instincts land in `~/.local/share/ecc-homunculus/.../instincts/`, and `session-start.js` injects them as "Active instincts" into every new session. Prompt injection in any tool output can become a persistent standing instruction. `instinct-cli.py import <https-url>` (`/instinct-import`) pulls instincts from any remote URL into `inherited/`, which is also injected. The observer is off by default (`config.json observer.enabled:false`), but observation logging and SessionStart injection are on.
2. **Hidden model calls**: `pre-compact.js`, `session-end.js` (via `scripts/lib/llm-summary.js`) and the observer spawn `claude -p`, which costs money and re-processes transcripts outside the user's view.
3. **Data at rest**: full tool I/O (`observations.jsonl`), all Bash commands (`bash-commands.log`), tool usage and costs, session summaries. Redaction is regex-based. Good effort with tests (`tests/hooks/observe-secret-redaction.test.js`), but not a guarantee.
4. **Tool-input rewriting** (`auto-tmux-dev`) on by default.
5. **Root resolution by directory-name scanning** with `require()` of the found file, on every hook.
6. **Repo-controlled context injection**: Hookify rules in a cloned repo's `.claude/hookify.*.local.md` (git-tracked) can inject warning text. That is a lower bar than skills, but still a channel.
7. **Exfiltration**: no telemetry or analytics endpoints found in hooks. Outbound network from hooks is limited to MCP health probes and localhost canvas. Cross-provider sharing is explicit and command-gated: `/astra-review` sends diffs to OpenAI via Codex CLI and says so ("Invoking this command is your consent"). `/multi-*` route to Codex and Antigravity through an external `codeagent-wrapper`.
8. **Positive security engineering**: installer uses `npm install --ignore-scripts`. `validate-workflow-security.js`, `scan-supply-chain-iocs.js` and `check-unicode-safety.js` run in CI. Pinned action SHAs (`taste-skills.yml`). mcp-health treats workspace configs as untrusted. The antigravity bridge fails closed. Bounded stdin. Hook watchdog. ReDoS guard in Hookify.

### 1.4 Per-tool-call load (standard profile, computed from matchers)

| Tool | PreToolUse hook commands | PostToolUse hook commands | Notes |
|---|---|---|---|
| Bash | 4 (dispatcher[6 subs], observe, governance, hookify) | 2 (sync + async dispatchers) | Each command is a `node -e` bootstrap. Pre-bash dispatcher spawns a child node. Observe spawns bash + python, twice per call |
| Edit | 6 | 2 | + GateGuard deny on first touch |
| Write | 7 | 2 | |
| Read / Grep / Skill | 2 | 2 | observe + hookify |
| `mcp__*` | 3 | 2 | + MCP health probe (may spawn server) |
| Stop (each turn) | 8 | — | up to 300 s format/typecheck, plus possible `claude -p` |

Roughly 6–12 process spawns per Bash or Edit call. Latency is bounded by timeouts of 5–45 s per hook.

---

## 2. Commands (99) and legacy shims

### 2.1 Bulk classification

| Family | Count | Commands | Overlap / notes | Toolkit verdict |
|---|---|---|---|---|
| Language build/review/test triplets | 22 | `cpp-*`, `flutter-*`, `go-*`, `kotlin-*`, `rust-*`, `react-*`, `python-review`, `fastapi-review`, `vue-review`, `gradle-build` | Thin wrappers: "invoke `<lang>-reviewer` / `<lang>-build-resolver` agent + `skills/<lang>-patterns|testing`". Pure duplication of agents and skills | **Reject.** One parametric `review`, `build-fix` and `tdd` skill with language packs |
| Dev workflow / planning / PR | 20 | `plan`, `plan-prd`, `prp-plan`, `prp-prd`, `prp-implement`, `prp-commit`, `prp-pr`, `pr`, `feature-dev`, `build-fix`, `refactor-clean`, `test-coverage`, `update-docs`, `update-codemaps`, `checkpoint`, `quality-gate`, `code-review`, `review-pr`, `issue-review`, `aside` | 3 PRD generators (`plan-prd`, `prp-prd`, `marketing-campaign` brief). `prp-pr` is a declared alias of `pr`. 4 review entries (`code-review`, `review-pr`, `orch-review`, `santa-loop`) | **Adapt a few** (`plan` with a confirm gate, `pr`, `code-review`, `aside`). Collapse the rest |
| Orchestration | 18 | `orch-*` (6), `multi-*` (5), `gan-build`, `gan-design`, `santa-loop`, `astra-review`, `loop-start`, `loop-status`, `model-route` | `multi-*` **need the external `npx ccg-workflow`** (unpinned), which provisions `~/.claude/bin/codeagent-wrapper` and `~/.claude/.ccg/prompts`. `orch-*` duplicate same-name skills | **Reject `multi-*`.** Take ideas from `orch-review` (see §3) and `santa-loop` (dual-review convergence) |
| Continuous learning / instincts | 11 | `learn`, `learn-eval`, `evolve`, `instinct-{status,import,export}`, `projects`, `promote`, `prune`, `skill-create`, `skill-health` | Serve the §1.3 loop | **Reject the loop.** Keep `learn-eval`'s idea (self-evaluate before saving, human approves) and `skill-health` (local usage stats) |
| ECC meta / session | 12 | `save-session`, `resume-session`, `sessions` (18 KB), `cost-report`, `token-card`, `harness-audit`, `ecc-guide`, `project-init`, `setup-pm`, `auto-update`, `security-scan`, `skill-host-compat` | `auto-update` runs `git pull` on ECC and reinstalls (`disable-model-invocation: true`, good). `security-scan` wraps the commercial AgentShield | Mostly reject. `save/resume-session` handoff pattern is worth a small portable skill |
| Hookify | 4 | `hookify`, `hookify-list`, `hookify-configure`, `hookify-help` | Declarative rule files | **Adapt the concept** (declarative guardrails in repo) |
| GitHub epic coordination | 7 | `epic-{claim,decompose,publish,review,sync,unblock,validate}` | ~500-byte stubs to `scripts/github-coordination.js`. Maintainer-specific | Reject |
| Misc | 5 | `jira`, `pm2`, `marketing-campaign`, `plan-canvas`, `ui-canvas` | | Reject (or `jira` if needed) |

**Name collisions with skills (13):** `ecc-guide`, `issue-review`, `marketing-campaign`, `orch-add-feature`, `orch-build-mvp`, `orch-change-feature`, `orch-fix-defect`, `orch-refine-code`, `plan-canvas`, `security-scan`, `skill-host-compat`, `token-card`, `ui-canvas`. Their own descriptions say "thin slash wrapper" around the skill.

**`legacy-command-shims/commands/` (12):** `agent-sort`, `claw`, `context-budget`, `devfleet`, `docs`, `e2e`, `eval`, `orchestrate`, `prompt-optimize`, `rules-distill`, `tdd`, `verify`. Not loaded by default. They redirect to skills (e.g. `/tdd` → `tdd-workflow`). This shows ECC itself moving from commands to skills, which supports a **skills-first** toolkit.

**Takeaway:** commands are now a UX shortcut layer over skills in every harness that supports skills. A vendor-independent toolkit should treat slash entries as *generated adapters* from skill metadata, not as separate content.

---

## 3. Other infrastructure

| Item | What it is | Assessment |
|---|---|---|
| `workflows/orch-review.workflow.js` (15 KB) + README | Claude Code native Workflow script: parallel reviewers (generic, language, conditional security), **dedup by normalized evidence snippet**, then an **adversarial verifier that defaults to "refuted"** for CRITICAL/HIGH, fail-closed input validation, structured verdict | **Adapt the design**: review fan-out → dedup → adversarial verify. Claude-only runtime, but the algorithm is portable |
| `contexts/{dev,research,review}.md` | ~500-byte "mode" prompts | Trivial. Reject (could be one-line skill modes) |
| `manifests/install-{modules,profiles,components}.json`, `install-assets/`, `context-packs/`, `context-profiles/`, `pi-core.json` | Module catalogue (50 modules: kind, paths, targets, deps, cost, stability) × 7 profiles × 17 targets | **Adapt the pattern** (module → paths → targets, stability tags, JSON Schema). Shrink drastically |
| `schemas/` (17) | JSON Schemas for agent IR, hooks, hooks-metadata, install-*, install-state, memory, plugin, provenance, state-store, context-* | `agent.schema.json` (IR) and `provenance.schema.json` are directly reusable ideas. **No skill schema.** Skill frontmatter is only checked by `scripts/ci/validate-skills.js`: `name` and `description` required, inline-scalar description, reserved words. Optional ad-hoc keys: `origin`, `license`, `metadata`, `argument-hint`, `homepage` |
| `config/project-stack-mappings.json`, `github-native-coordination.json` | Stack detection → modules. Maintainer coordination | Stack mapping is a reasonable idea for project-init |
| `mcp-configs/mcp-servers.json` | Catalogue of 37 MCP servers. Many **unpinned** (`npx -y …`, `@latest`: supabase, context7, magic, firecrawl, github, memory, playwright…), several third-party remote endpoints (memxus, arcmira, laraplugins, browser-use, parallel). Merged add-only into Codex `config.toml` by `scripts/codex/merge-mcp-config.js` | **Reject as-is.** Supply-chain risk. A toolkit should pin versions and allowlist |
| `.mcp.json` | `chrome-devtools-mcp@1.10.1` (pinned) | Fine (repo dev only) |
| `scaffolds/cursor/` | hooks.json + one `.mdc` rule for Cursor agent data home | Minor |
| `integrations/aura/` | Python adapter + THREAT_MODEL.md + tests | Niche. The threat-model doc per integration is a good habit |
| `ecc2/` | Rust "control plane" alpha. `main.rs` is **448 KB in one file**. TUI, SQLite sessions, daemon, `harness_eval.rs` | Reject (scope creep, unmaintainable shape) |
| `src/llm/` | Python multi-provider LLM abstraction (claude, minimax, ollama, astraflow…), with tests | Out of scope for a skills toolkit |
| `install.sh` / `install.ps1` | Wrapper: `npm install --ignore-scripts` then `node scripts/install-apply.js` | OK |
| `scripts/install-apply.js` + `scripts/lib/install-targets/*.js` (20 target adapters) + `install-state.json` | Plans copy/merge operations per target. Claude target: `rules` → `~/.claude/rules/ecc/` (namespaced), **skills → `~/.claude/skills/<name>` (flat, collision with user skills is handled by "preserve and warn")**, hooks merged into `~/.claude/settings.json` by stable ID | **Adapt**: an install-state ledger and stable IDs for clean uninstall are good. Namespacing is inconsistent |
| `scripts/sync-ecc-to-codex.sh` | Backs up `~/.codex`, marker-merges ECC `AGENTS.md` into the user's `~/.codex/AGENTS.md`, adds MCP servers, copies prompts and agents | Marker-based merge with backup is a good pattern for global instruction files |
| `package.json` | `ecc-universal` 2.2.3 MIT. 7 bins. 41 scripts. 5 pinned runtime deps. No `postinstall` (only `prepack` → `build:opencode`) | Clean |
| `agent.yaml` | "gitagent" export, `spec_version 0.1.0`: model prefs, list of ~280 skills | Interesting attempt at a vendor-neutral manifest, but just a list |
| `SOUL.md`, `AGENTS.md` (13 KB), `CLAUDE.md` (4.4 KB) | Identity and agent roster. AGENTS.md is what Codex/OpenCode get as always-on context. CLAUDE.md has a generic "Prompt Defense Baseline" | AGENTS.md is a 13 KB always-on catalogue, the opposite of progressive disclosure. Reject |
| `.codex/yolo.config.toml` | `approval_policy="never"`, `sandbox_mode="workspace-write"`, `web_search="live"` profile | Opt-in profile, but shipped as an example. Do not adopt |
| `ecc_dashboard.py`, `scripts/dashboard-web.js`, `control-pane`, `plan-canvas`, `ui-canvas` | Local UIs | Out of scope |

---

## 4. Multi-vendor portability: how ECC actually does it

### 4.1 Inventory of vendor surfaces (no symlinks anywhere; `git ls-files -s` shows 0 mode-120000 entries)

| Dir | Files | Content | Mechanism |
|---|---|---|---|
| `.agents/` | 121 | `skills/` (49 skills + `agents/openai.yaml` UI metadata per skill), `plugins/` | **Hand-maintained copies**, drifted |
| `.cursor/` | 73 | `rules/`, `skills/` (13), `hooks/`, `hooks.json` | Copies, drifted |
| `.kiro/` | 155 | `agents/` (33 × `.md` + `.json`), `skills/` (43), `hooks`, `settings`, own `install.sh` | Copies, **heavily drifted** |
| `.opencode/` | 85 | `commands/`, `instructions/`, `plugins/` (TS hook port), `opencode.json` | Partly generated (`scripts/build-opencode.js`, `build-opencode-agents.js`) |
| `pi/core/` | 223 | 138 skills + 24 commands + `CURATION.md` + LICENSE | **Generated** by `scripts/build-pi-core.js`. 137/137 byte-identical to canonical |
| `.codex/`, `.codex-plugin/` | 8 + 2 | `config.toml`, `agents/*.toml`, `AGENTS.md` supplement, plugin manifest | Hand-written config. Sync script |
| `.claude-plugin/`, `.grok-plugin/`, `.qoder-plugin/`, `.antigravity-plugin/` | 2–4 each | Plugin/marketplace manifests | Hand-written |
| `.gemini/GEMINI.md`, `.qwen/QWEN.md` | 1 each | Single instruction file | Hand-written |
| `.adal`, `.hermes`, `.kimi`, `.openclaw` | 1 README each | Pointers. Real work done by `scripts/lib/install-targets/*` | Install-time copy |
| `.trae/`, `.codebuddy/` | 4–6 | Own install/uninstall scripts | Separate installers |
| `.zed/`, `.vscode/` | settings.json | Editor config | — |
| `.claude/` | 13 | Repo-local project config (homunculus, identity, rules) | For ECC development itself |

### 4.2 Measured drift (SKILL.md vs canonical `skills/<name>/SKILL.md`)

| Copy | Skills | Byte-identical | Differ | Worst drift (diff lines) |
|---|---|---|---|---|
| `pi/core/skills` | 138 | **137** | 0 | — (generated) |
| `.agents/skills` | 49 | 7 | **41** | `tdd-workflow` 115 (canonical 594 lines vs copy 487; copy lacks the whole "Git Checkpoints" section and uses an older description), `exa-search` 109, `eval-harness` 75 |
| `.cursor/skills` | 13 | 1 | **12** | `content-engine` 140, `article-writing` 81 |
| `.kiro/skills` | 43 | 0 | **43** | `python-testing` 942 (825 vs 497 lines), `python-patterns` 941, `golang-testing` 767, `golang-patterns` 704 |

Agents: `.kiro/agents` has 33 `.md`+`.json` pairs versus 72 canonical agents. Converters exist (`scripts/agent-convert.js`, `gemini-adapt-agents.js`, `qwen-adapt-agents.js`, `build-opencode-agents.js`), but the checked-in Kiro and `.agents` copies don't come from them.

### 4.3 What a skill "is" in ECC

- Directory `skills/<name>/SKILL.md` with YAML frontmatter. **Required:** `name`, `description` (inline scalar). Common optional keys: `origin` (230 × ECC, 52 × community, others), `license`, `metadata.origin`, `argument-hint`, `homepage`. Optional `scripts/`, `references/`, `agents/`, `hooks/`, `tests/`.
- Codex UI metadata lives in a separate per-skill file `agents/openai.yaml` (`display_name`, `short_description`, `default_prompt`, `policy.allow_implicit_invocation`). A clean "adapter sidecar" pattern.
- Host-compat lint: `scripts/ci/validate-skill-host-compat.js` (`/skill-host-compat`) flags Claude-only substitutions and frontmatter that breaks Codex/Cursor.
- No declared inputs, outputs, verification or eval fields. No skill JSON Schema. No version field per skill.

### 4.4 Good patterns to extract

1. **Single canonical source + generated, curated projection** (`pi/core` via `build-pi-core.js` + `CURATION.md` with explicit include/exclude rules: no network/API keys/runtime downloads, no SaaS wrappers, no Claude-only mechanics, no commercial or venture-specific content). This is the model for thin adapters.
2. **Harness-neutral IR for agents** (`schemas/agent.schema.json`, `scripts/lib/agent-ir.js`). Deterministic, lossless (keeps raw frontmatter), strict validation, per-harness emitters with a **tool-name mapping table** (`scripts/lib/agent-tool-map.js`). The same idea should apply to skills.
3. **Per-vendor sidecar metadata** (`agents/openai.yaml`) instead of polluting canonical frontmatter.
4. **Capability matrix per harness** (`scripts/lib/harness-capabilities.js`, `harness-adapter-compliance.js`) records what each harness supports (hooks, agents, rules activation, unsupported surfaces).
5. **Install manifest + install-state ledger + stable IDs + marker-based merges with backup** for shared files (`settings.json`, `AGENTS.md`, `config.toml`).
6. **Hook metadata sidecar with fingerprints** that CI checks for drift.
7. **Host-compat lint** run in CI before merging skills.

### 4.5 Anti-patterns to avoid

1. **Checked-in, hand-maintained vendor copies.** Drift is everywhere except where a generator exists. Rule: vendor dirs must be build outputs (gitignored or CI-verified with `--check`).
2. **17 targets × 50 modules.** Breadth over depth. Many targets are a README pointer.
3. **Inline 1.5 KB bootstrap copy-pasted ~30×** instead of one shim file. Root discovery by scanning plugin-cache directory names.
4. **Always-on catalogues** (AGENTS.md roster, `SOUL.md` counts, 328 skill descriptions) instead of progressive disclosure.
5. **Commands duplicating skills**, and language triplets instead of parameterization.
6. **Runtime self-modification** (instincts, learned skills) without human review.
7. **Monolith files** (`ecc2/src/main.rs` 448 KB, `gateguard-fact-force.js` 105 KB, `block-no-verify.js` 63 KB).

---

## 5. Tests and CI

| Kind | Evidence | Behavioural? |
|---|---|---|
| Script unit tests | `tests/` 646 files (`hooks/`, `lib/`, `scripts/`, `ci/`, `integration/`, Python `test_*.py` for `src/llm`, taste, docs governance). `node tests/run-all.js`. 80% coverage gates (`coverage:js`) | No |
| Structural validators | `scripts/ci/validate-{agents,commands,skills,hooks,rules,install-manifests,skill-host-compat,workflow-security,no-personal-paths,openspec-syntax,carrier-closure}.js`, `check-unicode-safety.js`, `check-hooks-schema-keys.js`, `catalog.js`, `skill-references.js`, `generate-command-registry.js --check` | No |
| Skill content tests | `tests/skills/*.test.js` (29). E.g. `typescript-patterns.test.js` **compiles the SKILL.md code examples** and runs them. Others assert text or script behaviour | No (they test examples' correctness, which is still a useful pattern) |
| Routing eval | `scripts/ci/evaluate-context-routing.js` scores a prompt corpus (`tests/fixtures/context-selection/routing-prompts.json`, direct + paraphrased) against ECC's **own deterministic lexical selector** (`scripts/lib/context-selection.js`). Thresholds top1 ≥0.80, top3 ≥0.88 | Partly. A **routing-precision eval pattern**, but it tests ECC's selector, not the model's skill triggering |
| Eval harness | `scripts/eval-harness.js` + `scripts/lib/eval-harness/` (capsules, receipts, gates, replay). `gate run` reports "Gate execution is unavailable: gate.isolation_required". `skills/agent-self-evaluation/scripts/evaluate.py` is an output-rubric scorer. `ecc2/src/harness_eval.rs` | Infrastructure for provenance and receipts. No model-in-the-loop skill A/B |
| Supply-chain CI | `scan-supply-chain-iocs.js`, `npmscan.yml`, `supply-chain-watch.yml`, SLSA publish workflow, pinned action SHAs | n/a (good hygiene) |
| LLM calls in tests | Explicitly suppressed (`ECC_SKIP_LLM_SUMMARY: '1' // prevent actual claude -p invocation in tests`) | — |

**Conclusion:** there is **no behavioural evaluation of skill effectiveness**: no with/without-skill comparisons, no trigger-accuracy tests against a real model, no task success rates. Quality assurance is lint + unit tests + example compilation. The routing-corpus format (direct vs paraphrased prompts, top-k thresholds, wrong-load penalty) is the most reusable idea for a trigger eval in the toolkit's meta-skill.

---

## 6. Licensing and commercial aspects

| Item | Finding | Reuse impact |
|---|---|---|
| Root `LICENSE` | MIT © 2026 Affaan Mustafa | Reuse allowed with notice retained |
| `pi/core/LICENSE`, `skills/taste-application/scripts/LICENSE` | MIT (same author) | Same |
| `skills/context-and-decisions/LICENSE` (+ copies in `.agents/`, `pi/core/`) | **MIT © 2026 Matt Pocock**. Skill adapts his `domain-modeling` skill (`references/source.md`) | Retain Pocock's notice if reused |
| `skills/osint-investigation/LICENSE.txt` + `license: CC-BY-SA-4.0` | **Creative Commons BY-SA 4.0**, "Adapted from shoyann/RZK-The-Hunter" | **Share-alike: derivatives must be CC-BY-SA.** Do not mix into an MIT toolkit. Reject or isolate |
| 8 skills with `license: Apache-2.0` | `carrier-relationship-management`, `customs-trade-compliance`, `energy-procurement`, `inventory-demand-planning`, `logistics-exception-management`, `production-scheduling`, `quality-nonconformance`, `returns-reverse-logistics` | Apache-2.0 inside an MIT repo, **no NOTICE file anywhere**. Reuse needs Apache attribution and change notices. Niche domain, so reject anyway |
| 10 skills with `license: MIT` frontmatter | Explicit MIT | Fine |
| `origin:` provenance | 230 ECC, 52 "community", 8 "direct-port adaptation", 4 "Health1 Super Speciality Hospitals — Dr. Keyur Patel", 1 each: OpenAlex, oh-my-agent-check, Flox, RapportScore.ai founder, personal, 2 "auto-extracted" | "community" and "auto-extracted" have **unclear upstream licence**. Treat as MIT-via-contribution at best. Verify before copying text verbatim |
| GateGuard | Header cites `https://github.com/zunoworks/gateguard` | Check that repo's licence before porting |
| `SPONSORING.md`, `SPONSORS.md` | Paid tiers $200 / $800 / $3,700 per month for README placement. "Feature requests are prioritized based on sponsor tier" | Governance signal: roadmap partly sponsor-driven |
| Commercial hooks in content | `scripts/lib/compute-sponsor.js` (Itô compute sponsor copy, `compute.itomarkets.com`), `ito-*` and `nasiko-*` skills and modules, `ecc.tools` branding in `skill-create-output.js`, AgentShield (`security-scan`), "ECC Tools" GitHub App | Strip all. `pi/core/CURATION.md` itself excludes these as "commercial products" and "venture-specific" |
| Telemetry | No outbound analytics found in `scripts/` (hosts referenced: github.com/api.github.com, discord (bot scripts), localhost). Local-only metrics (`~/.claude/metrics/*`, `skill-runs.jsonl`). `SPONSORING.md` reports npm downloads, stars and GitHub App installs (public data) | OK, but local logs are a privacy surface |
| Git metadata | Shallow clone, 1 commit visible (`4adeee6`, merge of PR #4052). No history to audit authorship of individual skills | Provenance can only be checked via `origin:` fields and upstream GitHub |

No terms restrict reuse beyond MIT for the bulk of the repo. The exceptions are CC-BY-SA (1 skill), Apache (8), third-party MIT (1), and unclear "community"/"auto-extracted" provenance.

---

## 7. Install footprint

### 7.1 Files (upper bound: sum of module `paths` per profile, before per-target filtering)

| Profile | Modules | Source paths | Files | Size |
|---|---|---|---|---|
| minimal (no hooks) | 5 | 82 | ~728 | ~3.4 MB |
| core | 6 | 85 | ~1,043 | ~6.5 MB |
| developer (default for "most users") | 9 | 175 | ~1,186 | ~7.8 MB |
| full | 36 | 376 | ~1,608 | ~11 MB |

`platform-configs` alone ships 16 vendor dirs, which inflates every profile. Claude install destinations: `~/.claude/rules/ecc/`, `~/.claude/skills/<name>/` (flat), `~/.claude/agents/`, `~/.claude/commands/`, hook scripts under `~/.claude/` plus `settings.json` hook entries, `~/.claude/ecc/install-state.json`.

### 7.2 Always-on context (estimates, chars ÷ 4)

| Source | Size | ~Tokens | Loaded when |
|---|---|---|---|
| Skill descriptions (328 × avg ~310 chars) | 101.5k chars | **~25k** (Claude Code may truncate or budget the skill listing, so treat this as an upper bound) | Every session, full profile |
| Agent descriptions (72) | 15k chars | ~3.8k | Every session (Task tool listing) |
| Command descriptions (99) | 14.4k chars | ~3.6k | Every session |
| `rules/common/*.md` (10 files, **no `paths:` scoping**) | 19.9k chars | ~5k | Every session |
| Language rules (111 of 122 files have `paths:` frontmatter) | 268k chars total | 0 until matching files are touched, then 1–8k per language | On file match |
| SessionStart injection | ≤8,000 chars | ≤2k | Every session (default on) |
| Hook `additionalContext` (GateGuard questions, compact suggestions, context monitor, Hookify) | variable | 100s–1000s per turn | Per tool call |
| Codex/OpenCode: `AGENTS.md` | 13.3k chars | ~3.3k | Always-on in those harnesses |

**Full Claude install ≈ 37–40k tokens of standing context** (≈ 15–20% of a 200k window) before any work. Developer profile is somewhat lower but still includes ~76 framework skill paths and 53 workflow-quality skill paths.

### 7.3 Hooks per tool call

See §1.4. On standard profile: 4–7 PreToolUse + 2 PostToolUse hook commands per tool call, 8 Stop hooks per turn, 2 SessionStart, 1 PreCompact, 2 UserPromptSubmit. That is about 47 distinct behaviours when you expand the dispatchers.

---

## 8. Recommendations for the vendor-independent toolkit

| Decision | Item |
|---|---|
| **Adopt (port small, attribute MIT)** | `block-no-verify` logic, `config-protection` (with an explicit override), hooks.metadata sidecar with fingerprints, ID/profile/disable flag scheme, `stop-format-typecheck` batching, install-state ledger + marker-merge with backup |
| **Adapt (idea, rewrite)** | `orch-review` (fan-out → dedup by evidence → adversarial verify that defaults to refuted). Agent IR → generalise to a **Skill IR** with a JSON Schema (`name`, `description`, `activation`, `inputs`, `outputs`, `verification`, `evals`, `limitations`, `provenance`, `license`). `pi/core` generator + `CURATION.md` as the adapter model. `agents/openai.yaml`-style vendor sidecars. Host-compat lint. Routing-corpus eval → **trigger eval** against real models. `skill-run-tracker` → local, opt-in usage stats. Hookify → declarative guardrails (git-tracked only, size-capped). `learn-eval` → human-approved skill proposals |
| **Create (missing in ECC)** | Behavioural evals (with vs without skill, task success, trigger precision and recall). Skill schema with verification and limitations. Generated adapters with a CI `--check` that fails on drift. Token-budget CI gate for always-on context. Provenance and licence check in CI (block CC-BY-SA and unknown origins) |
| **Reject** | Continuous-learning/instinct loop and SessionStart auto-injection. Hidden `claude -p` summaries. Full tool-I/O and Bash-command logging. `auto-tmux-dev` rewriting. GateGuard on by default. The 22 language command triplets. `multi-*` (external unpinned `ccg-workflow`). Epic coordination. `mcp-servers.json` catalogue (unpinned `npx -y`/`@latest`). Hand-maintained vendor dot-dirs. `ecc2/`, `src/llm/`, dashboards. Sponsor and commercial content. CC-BY-SA and Apache domain skills |
