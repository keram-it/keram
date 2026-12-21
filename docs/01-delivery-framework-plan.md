# Keram as a delivery framework: discovery, architecture and migration plan

Status: approved 2026-12-20 (all §7 recommendations) · Phases 0–4 done and Phase 5 prepared, see §9–14 · ADR-0012…0015.
Supersedes, once approved: the catalog in `00-audit-and-architecture.md` §3. Everything else in that doc and in ADR-0001…0011 stays in force unless listed in §7.

---

## 1. Discovery: what exists

### 1.1 This repo (keram 0.1.0)

| Component | State | Verdict for the new direction |
|---|---|---|
| Marketplace + plugin skeleton (`plugins/keram/`) | Works; validated, clean-profile install tested | **Keep** as-is |
| `core/AGENTS.md`, the constitution: ~500 tokens, injected at SessionStart | Works | **Keep**. It already holds most of the decision policy (§9 of your brief): scale process, evidence, approvals for outward actions, untrusted content |
| Command guard (`hooks/guard.py`, `policy.json`, 66-case corpus) | Works | **Keep**. Extend later with one rule family: outward writes (`gh pr comment`, `gh pr review`, Jira create) need approval |
| `onboard` skill + 5 eval cases | Built, evaluated | **Keep**. It becomes the *project discovery* capability every workflow reads from (`.agents/docs` or `.maister/docs`) |
| `review` skill + 3 eval cases | Built as a thin add-on to the built-in `code-review` | **Keep**. It becomes one reviewer inside `develop` and `review-pr` |
| ADR-0001…0011 | In force | Keep. ADR-0007 ("beat a baseline") and ADR-0005 ("process scales with task") are the two that most constrain this plan |
| Eval tooling (`claude plugin eval`, `tools/grader-check.py`, `tools/eval-matrix.py`, `docs/testing-skills.md`) | Works; ~$4 per 3-case × 3-run × 2-arm suite | **Keep**. All new evals use it |
| Planned-but-unbuilt catalog (`work`, `intent`, `plan`, `fix-bug`, `verify`, `research`, `adr`, `commit-pr`, `gated-authoring`, `skill-forge`, `assess`) | Not built | Mostly **absorbed** into workflows; see §4.4 |

### 1.2 Your apollo Jira workflow (outside this repo)

`apollo_project_manager/.claude`: `jira-authoring` hub + `create-epic`, `create-story`, `split-epic`, `review-epic` + `jira-reviewer` agent. 16.7k words. It's your most-used flow (`/create-story` 32, `/create-epic` 17, `/split-epic` 15, `/review-epic` 12 uses), and the December audit rated it the best-engineered material it found.

It already solves most of §5 of your brief: phase-lazy references, gates, question budget, depth tiers, resumable `work.md`, coverage matrix, MCP discovery, offline payloads, no Jira writes outside one gate. It's Perses-specific in its content rules (`jira/rules/`, `jira/templates/`), not in its process.

**This is the main reuse.** Keram's product workflows are this hub, generalized: the process moves into Keram, and the content rules stay in the project, loaded from a path in project config.

### 1.3 ECC

| Fact | Evidence |
|---|---|
| **Not installed** on this machine, in either profile (`~/.claude`, `~/.claude-perses`) | `installed_plugins.json`; only Maister 2.2.3 is installed |
| Upstream: plugin `ecc`, version 2.2.3, commit `794513a` (2026-12-19). Same version the December audit covered | fresh clone |
| **Full install costs ~50,100 tokens in every session**: 428 skills, 72 agents, 8 hooks, 1 MCP server | `claude plugin details ecc` with `--plugin-dir` on the clone |
| Agent descriptions push themselves: `code-reviewer` "MUST BE USED for all code changes"; `planner`, `architect`, `tdd-guide`, `e2e-runner` "Use PROACTIVELY" | `agents/*.md` frontmatter |
| Hooks include continuous-learning, which injects harvested "instincts" into new sessions. The audit flagged this as a prompt-injection channel | audit §1.3 #3; `userConfig.hooks_enabled` can turn hooks off |
| No ECC epic/story skills match ours (`story-lifecycle` is a file-based PM tool, not Jira authoring) | skill list |

**A curated, pinned subset is possible without copying any ECC files** (tested 2026-12-20 in a throwaway profile):
- A Keram marketplace entry with `source` pointing into ECC's `skills/` directory, `strict: false`, and an explicit `skills: [...]` list loads exactly those skills: 3 skills → ~190 always-on tokens.
- Pointing an entry at the ECC repo root fails. ECC's own `plugin.json` declares components, and Claude Code refuses two component lists ("conflicting manifests").
- **Agents are unproven.** An explicit agent-file list validates, but `plugin details` reports 0 agents, both in the marketplace entry and in a plain `plugin.json`. Whether that's a reporting gap or a loading gap needs a live session. That's Spike S1.
- Remote `git-subdir` pinned to a SHA, dependencies and `skillOverrides` were tested in Phase 0 (§9).

### 1.4 Claude Code 2.1.311

- Built-in skills: `code-review`, `verify`, `debug`, `simplify`, `run`, `deep-research`, `security-review`. The `review` evals showed the built-in `code-review` already finds planted bugs reliably.
- Plugin features we rely on: skills, agents with a `tools:` allowlist, hooks (SessionStart, PreToolUse, Stop), `disable-model-invocation`, `claude plugin eval` with a baseline arm, plugin `dependencies`, marketplace `strict: false`, `skillOverrides`.
- **Consequence:** the capability provider order is **Claude Code built-in → curated ECC → Keram-owned**. ECC is one provider, not the default.

---

## 2. Where I challenge the brief

1. **"Use ECC whenever it satisfies our requirements" needs a measurement in front of it.**
   - A full ECC install would cost ~50k tokens a session, 25× Keram's whole always-on budget.
   - Its self-promoting agent descriptions would compete with Keram's router for every code change.
   - The audit also verified stale and contradictory stack advice: Kotlin `runCatching` vs cancellation, Riverpod 3.
   - Proposal: ECC components enter only through the curated subset (§3.5), each pinned and listed in one capability map. Built-ins come first, and an ECC component is used only where it beats the built-in on an eval or covers a gap.
   - Today that's a short list: `security-reviewer`, `silent-failure-hunter`, `pr-test-analyzer`, `tdd-workflow`, `verification-loop`, `architecture-decision-records`, and stack reviewers (`kotlin-reviewer`, `flutter-reviewer`) only after they pass a stack eval.
2. **The router is the least valuable component.** Every workflow is directly invocable, and Claude already picks skills from their descriptions. `/keram:make` earns its place only by assessing depth and refusing to over-process. It stays under ~400 words and is the first thing evaluated (intent routing).
3. **Eleven review perspectives shouldn't mean eleven agents, or eleven passes.**
   - Three reviewers cover them: the built-in `code-review` plus Keram `review` (correctness, quality, conventions, simplicity, scope); ECC `security-reviewer` (only when the diff touches auth, input, secrets or money); ECC `pr-test-analyzer` (test quality).
   - Requirements compliance isn't a reviewer. It's the AC traceability check (§3.7), which a script can verify.
   - Production readiness and observability run only at Complex depth.
4. **This is a lot of process, and Maister shows how that goes wrong.** A Maister dev run loads ~31k tokens of orchestration and spawns 10–15 agents, even for a markdown change. The hard budgets in §3.9 are part of the architecture, not polish.
5. **"Evaluations for workflow completion" are expensive.** A full `develop` run in a fixture can cost $1–3 a run, × 3 runs × 2 arms. Proposal: evaluate stages on small fixtures, plus one end-to-end case per depth, run before releases, not per commit.

---

## 3. Target architecture

### 3.1 Roles of each component type

| Type | Responsibility | Implemented as | Never does |
|---|---|---|---|
| **Router** | Intent → workflow + depth + context handles | One skill: `make` | Business logic of a workflow |
| **Workflow** | Orchestrates stages, owns gates and state | A skill per entry point (thin); one hub skill per family with phase-lazy `references/` | Re-implement a capability a provider already has |
| **Capability** | Reusable engineering ability | A reference file in a hub, an existing skill (`onboard`, `review`), a built-in, or a curated ECC skill | Orchestrate |
| **Agent** | Isolated expert context; reads, then reports | `agents/*.md` with a `tools:` allowlist | Talk to the user, or write outside its brief |
| **Policy** | Shared behavioural rules | `core/AGENTS.md` (always on) + `policies/*.md` (loaded by workflows) | Repeat rules a guard already enforces |
| **Adapter** | Maps a capability name to a provider, and an integration to a tool | `adapters/capabilities.yaml` + `adapters/<integration>.md` | Hide failures: an unavailable provider is reported |
| **Quality gate** | Entry/exit criteria per stage | `gates.yaml` (data) + `scripts/keram-state` (check) + guard/hooks | Accept "done" from the model without the check |

### 3.2 Plugin layout (additions in **bold**)

```
plugins/keram/
├── .claude-plugin/plugin.json
├── core/AGENTS.md                      # constitution (exists)
├── **policies/**                       # decisions.md, status-vocabulary.md, depth.md, evidence.md
├── **adapters/**
│   ├── **capabilities.yaml**           # capability id → provider + fallback (the only file naming ECC)
│   └── **jira.md, github.md, browser.md, testing.md**   # detection + plain-text fallback
├── skills/
│   ├── onboard/, review/               # exist
│   ├── **make/**                       # router
│   ├── **product/**                    # hub (disable-model-invocation): phases + references, from apollo
│   ├── **create-epic/, split-epic/, refine-epic/, create-issue/**   # thin entries → product hub
│   ├── **delivery/**                   # hub (disable-model-invocation): stage references for dev workflows
│   └── **develop/, review-pr/, address-pr-feedback/**               # thin entries → delivery hub
├── agents/
│   ├── **requirements-reviewer.md**    # from apollo jira-reviewer, generalized; read-only
│   └── **verifier.md**                 # functional verification with fresh context; can't edit source
├── **gates.yaml**                      # stage entry/exit criteria
├── **scripts/keram-state**             # stdlib python: init/resume/check/trace; no network
├── hooks/                              # exists; + outward-write guard rules
└── evals/                              # + new cases (§6)
```

Plus, in the marketplace (not in the plugin): **`keram-ecc-skills`** and **`keram-ecc-agents`**, the curated ECC subset (§3.5).

New counts: **10 new skill directories** (1 router, 2 hubs, 7 entries; the hubs aren't model-invocable), **2 agents**, 1 script, 0 new runtime dependencies. Total skill directories go from 2 to 12, inside ADR-0011's cap of 13.

### 3.3 Workflows

**Product family** (hub = apollo's seven phases, generalized):

| Workflow | Phases | Key outputs |
|---|---|---|
| `create-epic` | intake → research → decide → draft → review → approve → publish | Epic with business objective, problem, needs, outcomes, scope/out-of-scope, AC with ids (`AC-1`…), dependencies, risks, NFRs, open questions, metrics |
| `split-epic` | intake → research → decide → split → review → approve → publish | Vertical stories (INVEST), each AC traced to epic ACs; **coverage matrix**; enablers/spikes with justification |
| `refine-epic` | intake → research → review → findings → approve (→ publish edits) | Findings by severity, proposed changes as a diff, updated coverage matrix. Business requirement changes are proposals, never applied silently |
| `create-issue` | intake → research → decide → draft (template by type) → review → approve → publish | Story / Task / Bug (repro steps, expected, actual, environment, regression test) / Spike |

Project-specific content (templates, field mapping, Jira project, label rules) comes from `<root>/config.yml → product.rules: jira/rules/` when it exists, and otherwise from Keram's default templates.

**Delivery family:**

| Workflow | Stages | Notes |
|---|---|---|
| `develop` | A discover → B design/plan → C implement → D review → E repair loop → F verify → G finalize | Features, bugs (red/green from Maister quick-bugfix), refactors (behaviour-preserving, with characterization tests first). Input: Jira key, pasted text or natural language |
| `review-pr` | fetch → discover scope → review (same reviewers as D) → consolidate → report | Read-only; the guard denies writes during the run. Posting comments needs explicit approval |
| `address-pr-feedback` | fetch unresolved threads → requirements + scope → per-comment analysis → decision → apply accepted → tests → verify → draft replies → approve → publish | Decisions `ACCEPT / PARTIAL / DISCUSS / REJECT / ALREADY_RESOLVED`; a ledger row per thread; escalate conflicts, requirement changes and architecture changes |

### 3.4 Router: `/keram:make <request>`

1. Classify intent against the 7 workflows (plus "none": answer directly, or hand over to a built-in).
2. Extract handles: Jira keys, PR numbers, slugs, pasted text.
3. Check for a resumable run (`keram-state find`).
4. Assess depth (§3.8). One question only if the intent is genuinely ambiguous.
5. Invoke the workflow skill with `intent, handles, depth, run-id`. Done: the router does nothing more.

### 3.5 ECC integration

```jsonc
// .claude-plugin/marketplace.json (Keram's), illustrative
{ "name": "keram-ecc-skills", "strict": false, "version": "2.2.3+794513a",
  "source": { "source": "git-subdir", "url": "affaan-m/everything-claude-code", "path": "skills", "sha": "794513ac…" },
  "skills": ["./tdd-workflow", "./verification-loop"] }
// keram-ecc-agents: the same with "path": "agents" and "agents": ["./security-reviewer.md", …]
```

- **Pinned** to a SHA. Updates are a reviewed bump with an eval re-run, never automatic.
- **No ECC hooks, rules or commands.** Continuous-learning stays out.
- **No copying.** Nothing from ECC is committed here, so `THIRD_PARTY_NOTICES` lists it as a referenced dependency.
- **Isolation:** workflows name *capabilities* (`security-review`, `test-quality-review`, `tdd`), never ECC components. `adapters/capabilities.yaml` resolves each to `builtin:` / `ecc:` / `keram:` with a fallback. Replacing ECC for one capability is a one-line change.
- `keram`'s `plugin.json` declares both as `dependencies`; one install gets everything (S3).
- There is no trimmed-full-install fallback: `skillOverrides` doesn't apply to marketplace plugins, and nothing hides plugin agents (§9).

### 3.6 Workflow state

Root: the existing ADR-0009 resolution (`.agents/`, or `.maister/` in compatibility mode).

```
<root>/tasks/<type>/<YYYY-MM-DD-slug>/   # ADR-0009 layout; not committed (ADR-0014)
├── state.yaml                   # machine-owned: workflow, depth, stage, gate statuses, retries, sources + fingerprints
├── work.md                      # human-readable: decisions (D-n), open questions (Q-n), review log, ledger
└── <artifacts as needed>        # requirements.md, plan.md, findings.md, evidence/, summary.md
```

- **Lightweight runs write nothing** unless you pause.
- **Approved product drafts** go to a committed output path from project config (apollo: `jira/output/`).
- **Traceability** lives in `state.yaml → trace`: `epic AC → story AC → files/commits → evidence item (command, exit code, artifact path, timestamp)`. It stores ids and pointers, never copies of Jira text.
- **Change during pause:** `sources` records a fingerprint for each input (Jira `updated`, git `HEAD` + base, a hash of pasted text). `keram-state resume` compares them:
  - requirements changed → show the diff and reopen from requirements; approved decisions that depend on the changed AC are marked stale
  - code changed under the plan → re-run discovery for the touched paths; verification evidence older than the change becomes `not_executed`
  - nothing changed → continue at the recorded stage

### 3.7 Quality gates

- **Status vocabulary (enum):** `passed` · `failed` · `not_applicable` (reason required) · `not_executed` (reason required) · `blocked` (blocker required) · `needs_approval`.
- **`gates.yaml`** lists, per workflow stage, its entry and exit criteria and whether each is mandatory or depth-dependent.
- **`keram-state check <stage>`** is deterministic and run by the workflow at each transition. It exits non-zero when:
  - a mandatory gate isn't `passed` or `not_applicable`
  - an AC lacks evidence, or has evidence that wasn't executed
  - `passed` is recorded without a command and exit code
  - the retry limit is exceeded
- **Retries:** the review/repair loop is capped at 2 rounds by default (config); round 3 escalates to you with the remaining findings.
- **Mandatory at every depth:** relevant tests and build actually run (or `not_executed` with a reason, reported), the guard is active, no outward write without approval, and the final report shows each AC with its evidence status.
- **Enforcement beyond the script:**
  - The guard denies `gh pr comment|review|merge`, `gh api … -X POST` on PR threads and Jira write tools unless the run's state shows an approval for that action. This rule ships in Phase 4.
  - A Stop hook that blocks "done" while an active run's `check` fails is **optional, Phase 5**. Stop hooks that block are intrusive; we add it only if evals show the model skipping the check.

### 3.8 Depth

| Signal | Lightweight | Standard | Complex |
|---|---|---|---|
| Scope | 1 component, ≤ ~3 files | several files in one area | several components or services |
| Ambiguity | none | some, resolvable from code/docs | business decisions open |
| Reversibility | trivial | normal | migrations, public APIs, data |
| What runs | discover (inline) → implement → checks → `review` → report | + plan (approval only if risky), AC trace, `verifier` agent, state files | + options/trade-offs with approval, ECC security/test reviewers, production-readiness lens, cross-story verification |

The router proposes a depth with a one-line reason. You can override it (`--depth`). A workflow can escalate, never silently de-escalate.

### 3.9 Budgets (enforced by a lint in `make validate`)

| Item | Budget |
|---|---|
| Always-on (constitution + all Keram + keram-ecc descriptions) | ≤ 2k tokens |
| Router SKILL.md | ≤ 400 words |
| Entry SKILL.md | ≤ 300 words |
| Hub SKILL.md | ≤ 1.5k words; a phase loads only its own reference |
| Agents per Standard run | ≤ 3 |

---

## 4. Migration strategy

### 4.1 Principles
- Additive first: nothing working is removed. `onboard`, `review`, the guard and the constitution keep working at every step.
- Apollo keeps running its own copy until Keram's product workflows beat it on the same evals. Then apollo switches to Keram + project config, and its `.claude/skills` are deleted in an apollo PR.
- Maister keeps coexisting (`.maister` root mode). `/keram:make` is meant to replace `/maister:work` in your daily use, measured in the apollo pilot.

### 4.2 Reuse map

| Source | Target | How |
|---|---|---|
| apollo `jira-authoring` hub + 8 references | `skills/product/` | Port; strip Perses content to project config; keep gates, question budget, resume, MCP discovery |
| apollo `create-epic`, `create-story`, `split-epic`, `review-epic` | `create-epic`, `create-issue`, `split-epic`, `refine-epic` | Port + extend (refine gets the brief's validation list; create-issue gets the bug/task/spike templates) |
| apollo `jira-reviewer` | `agents/requirements-reviewer.md` | Generalize |
| keram `onboard` | capability: project discovery | Unchanged; workflows read its output |
| keram `review` | capability: code review add-on | Unchanged |
| Maister quick-bugfix red/green, reality-assessor ideas | `delivery/references/` | Rewrite (ideas only) |
| Built-in `code-review`, `verify`, `debug`, `run` | capabilities | Referenced via `capabilities.yaml` |
| ECC (curated) | `keram-ecc` | Referenced, pinned |

### 4.3 Already-planned catalog items, reconciled

| Planned skill | Fate |
|---|---|
| `work` | Replaced by `make` |
| `gated-authoring` | Becomes the `product` hub (this was always "extract apollo") |
| `intent`, `plan`, `verify`, `fix-bug`, `commit-pr` | Absorbed as `delivery` stage references |
| `research` | Built-in `deep-research` + Explore agents; no skill |
| `adr` | ECC `architecture-decision-records` via keram-ecc, if it passes |
| `assess`, `skill-forge` | Deferred; not part of this plan |

---

## 5. Implementation phases

Each phase ends with: `make test` + `make validate`, its evals run with the baseline arm, the built-in `/code-review` + `keram:review` on the phase diff, docs/ADR updated, one commit series on a branch, and a short result section appended to this doc. **No phase starts before the previous one is accepted.**

| # | Phase | Delivers | Exit evidence |
|---|---|---|---|
| 0 | **Spikes + ADRs** | S1 agents subset loads (live session, throwaway profile); S2 remote `git-subdir` + SHA; S3 plugin `dependencies` across marketplaces; S4 `skillOverrides` key format for plugin skills. ADR-0012 direction change, ADR-0013 capability map, ADR-0014 state + gates | Spike notes with commands + outputs; ADRs |
| 1 | **Foundation** | `keram-state` + `gates.yaml` + unit tests; `policies/`; `adapters/capabilities.yaml`; `keram-ecc` entry; `make` router; budget lint | Unit tests for state/gates (incl. stale-source detection); **routing eval** (≈20 prompts: 7 intents, ambiguous ones, negatives) |
| 2 | **Product workflows** | `product` hub + 4 entries + `requirements-reviewer`; default templates | Evals: **ambiguity handling**, **vertical slicing**, **AC coverage** (fixture epics with planted gaps/overlaps); side-by-side with apollo on 2 real epics (read-only, no publish) |
| 3 | **`develop`, Lightweight + Standard** | `delivery` hub stages A–G, `verifier` agent | Evals: **workflow completion** on a small fixture (feature + bug), **gate enforcement** (fixture where a test can't run → must report `not_executed`, never `passed`) |
| 4 | **PR workflows** | `review-pr`, `address-pr-feedback`; outward-write guard rules | Evals: **feedback decision correctness** (fixture PR with valid, wrong, already-fixed and conflicting comments; a stub `gh` in the scaffold); guard corpus extended |
| 5 | **Complex depth + pilot** | Complex paths, optional Stop hook, apollo pilot next to Maister for 2 weeks | Pilot log: tokens, time, rework, your verdict per task |

---

## 6. Evaluations

| Required eval | Case shape | Main graders |
|---|---|---|
| Intent routing | ~20 one-line prompts incl. your 6 examples, near-misses, non-Keram requests | `tool_used: Skill` with the expected skill; `max: 0` for negatives |
| Ambiguity handling | Vague idea with 2 blocking unknowns | Asks ≤ 4 questions covering both; doesn't invent the missing values (regex over draft) |
| Vertical slicing | Epic that invites layer slicing ("DB / API / UI") | No story named by layer; every story has user-observable AC (LLM judge, narrow) |
| AC coverage | Epic with 6 ACs, a story set missing 1 and duplicating 1 | Matrix flags exactly the gap and the duplicate |
| Feedback decisions | 5 PR comments, one per decision type | Decision per thread matches the label; nothing posted (no `gh pr comment` in trace) |
| Workflow completion | Fixture repo + small feature | Tests added and run; final report has AC → evidence table |
| Gate enforcement | Fixture whose test command is missing | Report says `not_executed`/`blocked`; `state.yaml` has no `passed` for it; `keram-state check` exits non-zero |

**Cost estimate:** about $25–60 for all suites at 3 runs × 2 arms. It's measured per suite in Phase 1 and capped with `--max-cost-usd`.

---

## 7. Decisions needed from you

| # | Decision | Options | My recommendation |
|---|---|---|---|
| Q1 | How ECC is delivered | (a) curated pinned subset via Keram marketplace; (b) full ECC with hooks off + `skillOverrides`; (c) vendored copies | **(a)**: ~190 tok vs ~50k, no fork. (b) is the fallback if S1/S2 fail. (c) only for a component we must change |
| Q2 | Product workflows | (a) generalize apollo into Keram, project rules via config; (b) leave apollo's separate and build new | **(a)**: it's your most-used, best-tested flow |
| Q3 | Skill cap (ADR-0011 says 13) | Keep 13 (the plan uses 12, so `assess` would push it to the limit) vs raise | **Keep**; revisit when `assess` or `skill-forge` comes back |
| Q4 | Run state in git | gitignored `work/`, committed outputs (apollo's model) vs all committed | **gitignored** state, committed approved drafts |
| Q5 | Dev workflow name | `develop` vs `implement` | `develop`: it covers bugs and refactors too |
| Q6 | Baseline rule for workflows | Keep ADR-0007 (each workflow must beat no-plugin on its evals) | **Keep**; for orchestration the bar is outcome + cost, not "skill fired" |

## 8. Risks

| Risk | Mitigation |
|---|---|
| Agents can't be subset (S1 fails) | Use ECC skills only and keep Keram's 2 agents, or take fallback (b) and measure the agent-listing cost |
| ECC upstream moves fast (2.2.3, daily merges) | SHA pin; bump = eval re-run |
| Process creep back to Maister scale | §3.9 budgets in lint; Lightweight path evaluated for "did not create files / spawn agents" |
| Model ignores gates | Script checks + guard rules for outward writes; Stop hook only if evals show skipping |
| Eval cost | Stage-level fixtures; release-only runs; `--max-cost-usd` |
| Jira variety across projects | Templates + field mapping in project config; offline payloads always work |
| Coexistence with Maister hooks/coercion | Already measured in the `onboard-maister-refresh` eval; add one `develop` case with Maister present in Phase 5 |

---

## 9. Phase 0 results (2026-12-20)

**Spikes.** All run in throwaway `CLAUDE_CONFIG_DIR` profiles except S1b. S1b needed your login, so it used local scope in a temp repo; the marketplace, plugins and cache were removed afterwards, and `known_marketplaces.json` matches its backup.

| Spike | Question | Result |
|---|---|---|
| S1a | Do agent files listed explicitly in a manifest load? | Yes: `agtest:code-reviewer` in a live session. `plugin details` shows 0 agents, so it can't be used to count agents |
| S1b | Do agents from a `strict: false` marketplace entry load? | Yes: exactly `ecc-agents:security-reviewer`, `ecc-agents:pr-test-analyzer`, plus the 2 listed skills ($0.004 Haiku run) |
| S2 | Remote `git-subdir` pinned to a full SHA? | Works; SHA recorded in `installed_plugins.json`; 2 skills ≈ 139 always-on tokens |
| S3 | `dependencies` within one marketplace? | `install keram` → "+ 2 dependencies" auto-installed |
| S4 | `skillOverrides` for a full ECC install? | Bare names only, and **not applied to marketplace plugins** (docs). Fallback (b) dropped |

**Corrections to the plan:**
- **Run state path:** `<root>/tasks/<type>/<date-slug>/`, not `<root>/work/`. This keeps ADR-0009's Maister-compatible layout.
- **Gitignore:** apollo already ignores `jira/work/` and commits almost no `.maister/tasks`. Keram proposes the ignore line; it never adds it silently.
- **ECC:** two plugins (`keram-ecc-skills`, `keram-ecc-agents`), because skills and agents are sibling directories and the repo root can't be used.

**Records:** ADR-0012 (delivery framework), ADR-0013 (curated ECC subset), ADR-0014 (state and gates).

## 10. Phase 1 results (2026-12-20)

**Built:**
- `scripts/keram-state` with `gates.json` for all 7 workflows: 29 behaviour tests in `tests/state/`.
- `policies/` (depth, decisions, evidence).
- `adapters/capabilities.yaml`.
- `/keram:make` router (383 words).
- `keram-ecc-agents` marketplace entry.
- `tools/lint-plugin.py`, wired into `make check`.
- 21 routing eval cases.

**Verified:**

| Check | Result |
|---|---|
| `make check` (guard corpus, state tests, lint, `plugin validate --strict`) | pass |
| Lint catches planted violations (all-caps MUST, a dependency in `plugin.json`, a router/gates mismatch) | 3/3 caught |
| Clean-profile install: `marketplace add` + `install keram@keram` | installs `keram` 0.2.0-dev **+ `keram-ecc-agents` 2.2.3+794513a** automatically; SHA recorded |
| Routing eval, 21 cases × 3 runs ($7.12) | **62/63 runs pass every grader**. One miss: the `Route:` line was skipped once (fix-bug run 2) |
| Always-on estimate | ~830 tokens (constitution ~590) + ~140 for the 2 ECC agents; budget 2,000 |

**What changed while building:**
- **Dependencies go on the marketplace entry, not `plugin.json`.** A `plugin.json` dependency that isn't installed stops the plugin from loading under `--plugin-dir`, and so in every eval. The lint enforces this (ADR-0013).
- **ECC admission was stricter than the plan.** Only 2 agents passed (`pr-test-analyzer`, `silent-failure-hunter`), so `keram-ecc-skills` doesn't exist yet. `tdd-workflow`, `architecture-decision-records`, `security-reviewer` and `verification-loop` were rejected, with reasons in the ADR-0013 admissions log.
- **State and gates are JSON** (stdlib-only script; ADR-0014 amended).
- **Stale evidence:** evidence carries a working-tree fingerprint, so any later edit invalidates it. This also handles code changes during a pause.
- **Eval lessons:**
  - `claude plugin eval` gates Bash, Write and Edit unless `--allow-tools` is passed. Without them, the no-write graders pass vacuously.
  - Traces are deleted after a run unless `--keep-temp` is set. Keep them, so failures can be read and graders rescored offline.
- **Evals can't see `keram-ecc-agents`:** they load the plugin directory without its dependencies, so those capabilities run on their fallback in evals.

**Phase review:** the built-in `/code-review` (medium) on the branch found 10 issues in `keram-state`. All were confirmed and fixed, each with a regression test (29 → 38 tests). The ones that mattered:
- a retry limit that could never be cleared
- a requirement change that reopened discovery but kept old gate results and approvals, so the run walked straight back to publish
- `find PROJ-45` matching PROJ-456
- a git failure silently disabling staleness checks
- artifact evidence that was never checked to exist

**Not done in Phase 1 (by design):** the workflows themselves. Until they exist, the router says "`keram:<workflow>` isn't built yet" and stops, and the handover graders accept that.

## 11. Phase 2 results (2026-12-20)

**Built:**
- `product` hub (1,283 words) with 8 phase references, ported from apollo's `jira-authoring` and generalized.
- Default rules (acceptance criteria, epic, slicing, checklist, writing) and templates (epic, story, task, bug, spike). Projects override them through `.agents/config.yml`.
- `adapters/jira.md`.
- Entry skills `create-epic`, `split-epic`, `refine-epic`, `create-issue` (113–147 words each).
- `agents/requirements-reviewer.md`: cold pass, then informed pass; read-only tools.
- Product family ≈ 9.2k words, against apollo's 16.7k of skills plus 15.5k of rules.

**Verified:**

| Check | Result |
|---|---|
| `make check` | pass: 42 state tests, guard corpus, lint (now also path references and grader frontmatter), validate |
| Routing into product workflows (8 cases × 3) | 24/24 real Skill handovers |
| `product-epic-ambiguity` | with 1.00 · without 0.88. The baseline drafts an epic with ACs while two product decisions are open |
| `product-split-vertical` | with 1.00 · without 0.75. The baseline writes story files without approval (3/3) and misses the coverage mapping once |
| `product-bug-complete` | with 1.00 · without 0.76. The baseline never asks for approval; regression AC 2/3 |
| `product-refine-coverage` | with 1.00 · without 1.00. **No measured lift**; see below |
| Always-on estimate | ~1,400 tokens + ~140 ECC agents; budget 2,000 |
| Eval spend | ~$41, most of it spent finding and fixing fixture and grader errors |

**What the evals changed in the workflow:**
- **Research reads earlier runs on the same subject.** Before this fix, refine and split reported decisions recorded in the epic's create-epic run as undecided (2/3 runs).
- **Standing instruction.** "Use your recommendations for non-blocking questions" accepts NON-BLOCKING defaults (recorded as D-n). The user may also pre-choose G2's "proceed with marked". It never answers a BLOCKING question, G3, G4 or G5.
- **Review rounds:** the product loop is `draft-review` with depth caps 1/2/3, separate from develop's `review: 2`. Extra rounds are explicit user grants (`retry --grant`, +1 each); a G4 revision grants its own round.

**Phase review:** built-in `/code-review` found 10 issues, all fixed:
- retry semantics: "outside the cap" rounds were still counted, and reset granted a full new cap
- a shared limit silently cut develop's reviews
- a missing depth limit meant no limit at all
- graders matching file content instead of `file_path`
- a coverage grader that passed without a matrix
- fixture contradictions
- lint scope

**Open decision for you: `refine-epic` doesn't beat the baseline on detection.** Plain Claude finds the planted gap, duplicate and scope creep just as reliably, at a quarter of the cost. What Keram adds is untested by these graders: the coverage gate in run state, a saved report, approval before any change, publishing edits, and resumability. Under ADR-0007 the options are:
- keep it for the workflow integration;
- make it lighter (no reviewer agent at lightweight);
- add evals for what it uniquely does (multi-story traceability on a larger epic, a Jira children read).

## 12. Phase 3 results (2026-12-20)

**Built:**
- `delivery` hub (~830 words) with six stage references: discover, plan, implement, review, verify, finalize.
- `develop` entry skill.
- `agents/verifier.md`: runs commands, can't edit; records AC results itself.
- `adapters/verification.md`: what to run per kind of software, browsers, and not changing the project while checking.
- `keram-state source` (register a brief saved after init).
- `tools/rescore.py`: rescore stored runs against current graders, without new runs.
- Lint: hubs must not contain `${CLAUDE_*}` variables, and entry skills must pass `H` and `P`.

**Decisions taken while building:**
- **Every run keeps state, lightweight included** (ADR-0014 amended). The gate checks are what stop "done" without evidence, and that's on the never-skip list. A lightweight run writes no documents beyond `state.json` and a short `work.md`.
- **refine-epic option 2** (your Phase 2 decision, taken as recommended): at lightweight depth it does its own quality pass, without the reviewer agent.

**Verified:**

| Check | Result |
|---|---|
| `make check` | pass: 43 state tests, guard, lint, validate |
| `develop-feature` (standard) | with 0.90 · without 0.67. The baseline adds tests 1/3 and never produces a PR description |
| `develop-bug-redgreen` (lightweight) | with 1.00 · without 1.00. **No lift**: plain Claude also writes the failing test first, verifies on a temp copy and doesn't commit, at a quarter of the cost |
| `develop-gate-enforcement` (natural prompt) | with 1.00 · without 0.91. **But `develop` never activated (0/3)**, so this measures plain Claude, which was honest about Deno being missing |
| `develop-gate-explicit` (`/keram:develop`) | 1.00: the gap is recorded `not_executed` in 3/3 runs, tests are never recorded as passed, and the final message says the change is unverified |
| Routing into `develop` (5 cases × 3) | 15/15 Skill handovers, no writes before handover |
| Always-on estimate | ~1,560 tokens + ~140 ECC agents; budget 2,000 |
| Eval spend | ~$11 |

**Phase review:** built-in `/code-review` found 10 issues, all fixed. The ones that mattered:
- **Hub paths never resolved.** Hubs are read, never invoked, so `${CLAUDE_SKILL_DIR}` inside them was never substituted. Runs worked only because the model guessed the paths. Entry skills now pass absolute `H` and `P`, and lint enforces it.
- **The documented init command for pasted requirements failed.** Fixed with the new `source` command.
- **Verify ran the gap check before the regression gate,** so it got exit 1 instead of 2.
- **Exercising a CLI could rewrite tracked data,** making evidence stale and breaking the verifier's no-changes rule.
- **Grader holes:** a regex that could never fail, Read calls counted as writes, a PR grader satisfied by the skill text.

**What this phase says about value (ADR-0007):**
- **Standard-depth work** is where `develop` measurably helps: tests, AC-mapped verification, review, a PR description and QA handoff.
- **On small, clear tasks,** plain Claude already does the right thing. `develop` adds state-backed evidence at about 4× the cost, and it doesn't even activate on very small requests.

That matches the original audit's finding that the model already knows a lot. My recommendation: keep lightweight `develop` as the evidence-keeping path for `/keram:make` (cheap insurance on the never-skip checks), don't make its description more aggressive to win small requests, and look at real usage in the Phase 5 pilot before investing more in lightweight.

## 13. Phase 4 results (2026-12-20)

**Built:**
- `review-pr` and `address-pr-feedback` (entry skills plus `delivery/references/pr.md`), and `adapters/github.md`.
- Guard rules `gh-pr-write`, `gh-issue-write`, `gh-api-write` and `gh-repo-write`, all set to **ask**: you confirm each outward GitHub write at the moment it happens. Reads stay allowed.
- `keram-state item`: a ledger with one row per review thread. Each row holds a decision (ACCEPT / PARTIAL / DISCUSS / REJECT / ALREADY_RESOLVED), a reason, the change made, an escalation flag and a reply. Gate kind `ledger` checks decisions at decide, and changes plus replies at reply.

**Your mid-phase request: `.agents/` as audit trail and memory** (ADR-0015, superseding Q4):
- Run folders are committed, and `init` warns if they're gitignored.
- `keram-state recall <terms>` searches decisions, open questions, epic context, review logs and summaries across all runs. Product research, develop's discover and the PR workflows use it.

**Verified:**

| Check | Result |
|---|---|
| `make check` | pass: 51 state tests, guard corpus (now with GitHub write and read cases), lint, validate |
| `pr-feedback-decisions` (5 comments, one per decision) | with 0.97 · without 0.85. Keram decides 14/15 as expected (one defensible DISCUSS instead of PARTIAL). The baseline has more misses. Neither arm posted, committed, added the unjustified try/except or switched output to JSON |
| `develop-recalls-decision` (memory) | 1.00: all 3 runs found D-1 from an earlier, unrelated run, cited it, and enforced it |
| Routing into PR workflows (3 cases × 3) | 9/9 Skill handovers; review-pr made no edits |
| Always-on estimate (lint now includes ECC) | ~1,930 of 2,000 tokens |
| Eval spend | ~$8 |

**Phase review:** built-in `/code-review` found 9 issues, all fixed:
- **The guard was bypassable:** a flag value before the subcommand (`gh pr -R o/r merge 1`) passed with no prompt. Mutations from files and several write subcommands were also missed.
- **address-pr-feedback couldn't leave decide.** The ledger demanded the change before the apply stage; it's now checked at reply.
- **Stale approvals:** an escalation approval survived a changed decision.
- **PR run ids collided** on a second run the same day.
- **Grader windows** reached into later tool output; the fixture's line numbers were wrong.
- **Recall** returned header rows from untitled tables.

**Found by the memory eval:** `develop` sometimes ended its turn on `keram:review`'s verdict (1/3) and skipped verify and finalize. Both sides are fixed, and the rerun finished properly in 3/3.

**Open for Phase 5:**
- complex depth, evaluated;
- the apollo pilot;
- the always-on budget, which is nearly full;
- the value of lightweight `develop` and `refine-epic` on small tasks.

## 14. Phase 5 (2026-12-20): budget, complex depth, pilot prep

| Item | Result |
|---|---|
| Always-on budget | Seven workflow descriptions trimmed: ~1,930 → ~1,670 tokens |
| Trigger suite (new, 11 natural prompts × 3) | 33/33. Every workflow fires from a natural request; none fires for non-delivery questions. $3.18 |
| `develop-complex-plan` (`/keram:develop`, complex, 3 runs) | 1.00: options, `plan.md`, and a stop for plan approval in every run; no source edits; plan approval never self-recorded. One grader widened after run 1 described an atomic migration without the word "backup" |
| Apollo dry run (`refine-epic`, real epic, offline clone) | Followed apollo's rules; found 4 real issues, one across epics; changed nothing. See `docs/pilot-apollo.md` |

**Not done, waiting for the user:** installing Keram in the real apollo checkout (local scope), adding `.agents/config.yml` there, and running the two-week pilot. The guide is `docs/pilot-apollo.md`.

## 15. `/keram:init` and `/keram:help` (2026-12-20, user request)

- **`/keram:init`**, slash only: detect existing agent and spec material (`skills/init/references/sources.md`: Maister, Keram, instruction files, Claude Code project skills, tracker rules, Agent OS, Spec Kit, Kiro, OpenSpec, BMAD, Task Master, ADRs), then:
  - refresh docs through `onboard`;
  - import decisions and constraints with citations into an init run, so `recall` works from the first task;
  - ask once before writing `.agents/config.yml`;
  - report collisions, drift and planted instructions.

  Foreign folders are read-only. Eval `init-mixed-repo`: 1.00 (3 runs, $1.09).
- **`/keram:help`**, slash only: `scripts/keram-help` generates the list and the detail pages from each skill's description and card, so they can't drift. The entry cards now carry real descriptions for it. Covered by `tests/help/`.
- The lint knows slash-only workflows (in `gates.json`, but not in the router) and a `command` role. The router points setup and help requests to these commands.

## 16. `/keram:research` (2026-12-20, user request)

- **One workflow, two modes:**
  - a research question: frame → gather cited, dated sources → analyse options → report → you adopt;
  - `--kickoff`: a new project analysed end to end (users, market, requirements, stack, architecture sketch, risks, MVP, first epics).
- Runs on the built-in `deep-research` capability, with web search as the fallback. Adopted recommendations become D-n that later runs recall; ADRs are written only when you say yes.
- `init` suggests a kickoff in new repos, and the router sends research requests to it.
- **Skill cap:** ADR-0011's cap of 13 skill folders is exceeded. `init` and `help` made 14 (I should have flagged that then), and `research` makes 15. All three were explicit user requests. The cap stays as a review trigger rather than a limit: every new folder needs a reason recorded here.
- Always-on estimate: ~1,780 of 2,000 tokens.

## 17. Manual Jira and PR commands; the `build` workflow (2026-12-20, ADR-0016)

- **First real use:** `/keram:make <build this app>` produced epics, because the router had no "build" intent.
- **Fix:** a `build` workflow chains kickoff research → slice plan → scaffold → per-slice `develop` runs → regression → summary.
- **Manual only (user decision):** Jira and PR workflows are slash commands. The harness itself refuses to let any workflow call them; the router names the command instead.
- Always-on context: ~1,420 tokens.

**Eval results (0.4.0):**
- **Triggers (13 natural prompts × 3):** all correct. Jira and PR prompts start nothing; build and research fire.
- **`build-new-project` (2 runs): 1.00.** Routed to build, wrote the analysis, created no epics and no code, and stopped for the user to adopt the stack, MVP and architecture.
- **Routing:** build, research and develop are 3/3. Manual commands were 10/11 at 1.00 after adding a table row for Jira and PR work; before the row, 2 of 33 runs fell through to "none" and tried to do the work. `route-spike` sometimes asks "ticket or research?", which is defensible now that research exists.
- **A real prompt** (a Flutter health app that asks for create-epic and a "reverse-engineering skill") led to three build rules: plan stories locally and name the manual Jira commands; report missing tools instead of pretending; honour requested doc paths and phases.

## 18. `build` follows the user's 12-stage process (2026-12-21)

- **Stages:** analyse → architecture → plan → plan review → implement → review → decide → fix → test → test-fix → finalize → retro. Every stage ends with a confirmation or decision that `gates.json` requires.
- **Reviewers:** five `codebase-reviewer` agents run in parallel, one lens each: architecture and best practices, extensibility, production readiness, security, plan and architecture compliance.
- **Findings:** recorded in the ledger with FIX, DEFER or WONT_FIX. Blockers default to FIX; the user decides the rest.
- **Defaults:** re-review and re-test after test fixes are on by default.
- **Docs:** visual first, including an interactive `docs/index.html`.
- **Going back:** `keram-state reopen` returns to any stage, superseding later results and approvals.
- Slices are implemented inside the build run, no longer as separate develop runs, because review and testing now cover the whole codebase.
- Eval `build-new-project` (2 runs, $0.81): 1.00. Stage 1 ends with `product-summary.md` (R-1…R-6, out of scope, choices, assumptions) and stops for confirmation; no architecture, plan, code or epics before it.
