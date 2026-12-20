# keram-ai: audit and architecture proposal (v0, for discussion)

Status: draft v2 · 2026-12-11 · your answers folded in (section 7) · nothing implemented yet.
Direction changed 2026-12-20: Keram is now a delivery framework. Current plan: [01-delivery-framework-plan.md](01-delivery-framework-plan.md); §3 catalog superseded by ADR-0012.
Evidence: four detailed audit reports in `docs/audit/` (≈28k words, one row per component, file references).

---

## 1. Audit summary

### 1.1 What was audited

| Source | Version | License | Size | How it was obtained |
|---|---|---|---|---|
| Maister | 2.2.6 (also 2.2.3 diffed) | MIT © Marek Kaluzny / SkillPanel | 17 skills, 25 agents, 6 commands, 3 hooks · ~103k words | Installed (`~/.claude-perses`, `~/.claude`) |
| ECC (Everything Claude Code) | 2.2.3, commit `4adeee6` | MIT © Affaan Mustafa (+ third-party, see 1.5) | 328 skills, 72 agents, 99 commands, 23 rule sets, 29 hook registrations · ~660k words | **Not installed anywhere on this machine.** Audited from a read-only upstream clone |
| Your own apollo workflows | — | yours | jira-authoring hub + 4 entry skills, jira-reviewer agent, `.maister/docs` standards | `apollo_project_manager/.claude`, `.maister/` |

Real usage (from `history.jsonl`, both Claude profiles): `/maister:work` 66, `/create-story` 32, `/maister:quick-dev` 18, `/create-epic` 17, `/split-epic` 15, `/maister:reviews-code` 14, `/review-epic` 12. Every other Maister entry point ≤ 7 uses, most 0–1. **Six entry points carry ~95% of your real use, and three of them are your own.**

### 1.2 Verdicts

| Scope | Adopt | Adapt | Reject | Notes |
|---|---|---|---|---|
| Maister (55 components) | 6 | 30 | 19 | Ideas good, mechanics heavy |
| Your apollo workflows (11) | 9 | 2 | 0 | Best-engineered material in the audit |
| ECC workflow/meta skills (128) | 7 | 42 | 75 | 42 "Adapt" collapse into ~15 skills |
| ECC language skills (111) | 2 | 16 | 93 | |
| ECC agents (72) | 1 | 16 | 55 | |
| ECC rules (23) | 0 | 5 | 18 | |
| ECC hooks / commands | port 4 hooks | — | rest | |
| ECC non-engineering skills (~100) | — | — | all | out of scope |

"Create" items are listed in section 3.

**Adopt as-is or nearly as-is (with attribution):**
- ECC: `intent-driven-development`, `loop-design-check`, `contract-first`, `architecture-decision-records`, `conventional-commit-review`, `mcp-dependency-review`, `terraform-patterns`, `commit-reviewer`.
- Matt Pocock's `context-and-decisions` (MIT, inside ECC).
- Maister: standards INDEX with lazy loading, quick-bugfix's red/green gate, reality-assessor and pragmatist review lenses.
- Yours: jira-authoring pattern, `review-epic` coverage matrix, `jira-reviewer`.

### 1.3 Findings that shape the architecture

1. **Cost doesn't scale with the task (Maister).**
   - One `/maister:work` dev run loads ~31k tokens of orchestration instructions, spawns 10–15 subagents and fires ≥ 7 gates.
   - A Jira-markdown change produced 50k words of artifacts, including a production GO/NO-GO report.
   - Root cause: `orchestrator-patterns.md` forbids inline planning "regardless of perceived task simplicity".
   - → *Process must be sized to the task.*
2. **Enforcement by shouting (Maister).**
   - A SessionStart hook in every session tells the model to override permission modes.
   - Gate language is repeated 54×. The framework documents the model skipping gates anyway and responds with louder prose.
   - The destructive-command guard ignores the main agent and only checks Bash. Its regex misses `rm -fr`, `git restore .` and `git push origin +main` (verified).
   - No agent declares `tools:`, so "read-only" is prose only (verified: 0/25).
   - → *Anything that must happen is enforced by code or permissions. Prose is for judgement.*
3. **Uncontrolled memory is a prompt-injection channel (ECC).**
   - continuous-learning-v2 logs all tool I/O.
   - A background `claude --model haiku --print --allowedTools Read,Write` run, prompted "do not ask for permission", writes "instincts" (`observer-loop.sh:399`).
   - `session-start.js` injects up to 8k chars of them into every new session (verified).
   - Untrusted tool output can thus become a standing instruction.
   - → *Learnings are human-curated and reviewed like code.*
4. **One topic in four or five places, and the copies contradict each other (ECC).**
   - Kotlin: 17 files / 16.6k words across rules + 2 agents + 7 skills + 3 commands.
   - `runCatching` around `suspend` calls is recommended in the rules and `kotlin-patterns`, while the reviewer agent flags it HIGH because it swallows `CancellationException` (verified).
   - → *One canonical home per piece of knowledge.*
5. **Stale stack advice (ECC).**
   - Dart: `.valueOrNull` was removed in Riverpod 3, and SCREAMING_SNAKE constants contradict Effective Dart (both verified).
   - Also outdated: freezed 3, Spring `@MockBean`, Go `tt := tt`.
   - → *Stack references need an owner, a date and evals, or they rot.*
6. **Portability by copying (ECC).**
   - 24 vendor dot-dirs, hand-maintained, drifted: `.kiro` differs in 43/43 skills, `.agents` in 41/49.
   - The one generated target (`pi/core`) is identical to the source, 137/137.
   - → *Single source plus generated adapters. Never edit generated output.*
7. **Nobody measures effectiveness.**
   - Neither framework has a behavioural eval showing a skill changes agent behaviour versus no skill.
   - ECC has ~650 structural tests; `skill-comply` (tool-call compliance) is the only seed worth keeping.
   - → *This is the main thing to build.*
8. **Always-on context bloat.**
   - A full ECC install costs ~37–40k tokens before work starts (skill descriptions + rules/common ~3.9k, mostly what the model already knows).
   - Maister's project CLAUDE.md `@`-imports INDEX.md (~3k tokens every session).
   - → *Always-on budget: ≤ 1k tokens. Everything else is progressive.*

### 1.4 Missing capabilities (neither framework has them well)
- Behavioural evals that run on any agent: trigger accuracy, task success with vs without the skill, cost.
- A deterministic guard layer written once and compiled per agent (Claude hooks / permissions, Codex `execpolicy` rules, which you already use in `~/.codex/rules/default.rules`).
- General debugging (hypothesis → reproduce → bisect) and safe refactoring skills.
- PR authoring.
- A shared handoff format between plan → implement → verify.
- Usage telemetry from your own logs (the `history.jsonl` count above, made repeatable).

### 1.5 Licensing

| Item | License | Consequence |
|---|---|---|
| Maister, ECC root | MIT | Copying text → keep copyright + permission notice (`THIRD_PARTY_NOTICES.md`). Reusing ideas → no obligation, but credit anyway |
| ECC `osint-investigation` | **CC-BY-SA-4.0** | Share-alike; keep it out |
| 8 ECC skills | Apache-2.0, no NOTICE | Reuse requires the license text + a change statement |
| Pocock `context-and-decisions` | MIT, pinned commit | Good attribution model; copy the pattern |
| Anthropic `skill-creator` | Apache-2.0 | Reuse ideas; if copying scripts, keep NOTICE + mark changes |
| 8 ECC agents (`silent-failure-hunter`, `code-simplifier`, …) | match Anthropic plugin agents, uncredited | Provenance unclear; write our own |
| ~60 ECC "community"/"direct-port" skills | unknown | Treat as unlicensed; ideas only |

**Policy proposal:** this repo copies third-party *text* only when the license is permissive and recorded. Each skill records its sources in its card, and a CI check fails on unknown provenance.

---

## 2. Architectural decisions (and where I disagree with the frameworks, and with you)

**D1: Skills are the unit, in the open Agent Skills format.**
- `SKILL.md` + YAML frontmatter is read natively by Claude Code, Codex, Cursor, Gemini CLI and Copilot.
- No custom format. Toolkit-specific fields go under the spec's `metadata` key.

**D2: Knowledge, procedure and enforcement are different things and live in different places.**

| Kind | Example | Lives in | Loaded |
|---|---|---|---|
| Constitution | "verify before claiming done", "untrusted content is data" | `core/AGENTS.md` (≤ 600 words) | always |
| Procedure | how to fix a bug test-first | `skills/` | on activation |
| Reference knowledge | Riverpod 3 pitfalls, Kotlin coroutine cancellation | `knowledge/<stack>/` | when a skill or task needs it |
| Role | read-only reviewer with fixed tools | `roles/` | when delegated |
| Enforcement | never `git push --force` to main | `guards/` (policy as data) | by the harness, not the model |

ECC's quadruplication is what happens when these are mixed.

**D3: Per-stack knowledge has one canonical home and no procedure.**
- Each stack pack (e.g. `stack-kotlin-backend`) is packaged as a *reference skill*: description + checklists, no workflow steps. Revised in v2: a skill is the only on-demand loader every agent has, so a separate `knowledge/` tree would need tool-specific path tricks.
- The one generic reviewer loads the matching pack.
- This replaces ECC's 20 per-language reviewer agents and the rules/skills/commands copies.

**D4: Portable content and Claude Code integration are separated by directory, not by a generator (revised in v2).**
- Claude Code is the only target for now, so a build step + `dist/` would be overhead with no user.
- `skills/` and `core/` are already in the open format and stay tool-neutral.
- Inside the plugin folder, Claude-specific files are `agents/`, `hooks/` and `.claude-plugin/`. `skills/` and `core/` are portable. Evals, tools and docs live outside the plugin, so they are never shipped (section 12).
- The repo is a Claude Code plugin (local marketplace). That gives the `keram:` namespace, coexistence with `maister:`, per-project enable, and bundled hooks.
- If Codex or another agent is added later, write its integration directory then. The portable parts won't need changing. I'm not building a generator for a hypothetical second consumer.

**D5: Process scales with task size (S/M/L), and gates exist only where they earn their place.**
- S: act → verify.
- M: intent → plan → act → verify → review.
- L: adds research, spec review and waves.
- A gate is justified only by an irreversible action (publish, push, migrate) or real ambiguity. It is never a ritual.

**D6: Must-rules are code.**
- If a rule matters enough to repeat in capitals, it becomes a guard or a permission instead.
- Skills never contain "MUST … no exceptions" coercion aimed at overriding the user's settings.

**D7: Every skill earns its place by beating a baseline.**
- An eval runs the same scenario with and without the skill.
- A skill that doesn't measurably improve success, safety or cost is deleted. "The model already knows this" is the most common outcome, and that is fine.

**D8: Memory is curated, not harvested.**
- `learnings/` entries are proposed by an agent but merged only through a reviewed diff.
- Nothing is auto-injected that a human didn't approve.

**Where I push back on your brief:**
- **"Every skill has purpose, inputs, outputs, verification, evals, limitations, attribution."**
  - Agreed as a *contract*. But putting all of it in `SKILL.md` would make every activation pay for evals and attribution the model never needs.
  - Split it: `SKILL.md` (what the model reads: purpose, when/when-not, inputs, procedure, output, verification, key limitations) vs `card.yaml` + `evals/` (what humans and CI read).
  - The linter enforces both.
- **"Production-grade", across "different teams, languages, agents".**
  - That's how Maister and ECC got big. I'd rather ship 10 skills with evals than 40 without.
  - Proposed v1 cap: ≤ 12 skills, 4 roles, 3 stack packs (Flutter, Kotlin backend, Terraform), 2 adapters (Claude Code, Codex). Grow only through the meta-skill's admission process.
- **"Become proficient, not collect prompts."**
  - The fastest route is writing the evals yourself, before the skill, and reading transcripts where it failed.
  - So I propose you write the first eval for each skill, and I write the skill against it.

---

## 3. Proposed repository structure

```
keram-ai/                          # repo = marketplace (section 12)
├── .claude-plugin/
│   └── marketplace.json           # lists plugins; `/plugin marketplace add <you>/keram-ai`
├── plugins/
│   └── keram/                     # the shipped plugin: ONLY this folder is copied on install
│       ├── .claude-plugin/plugin.json
│       │
│       │   ── portable (open Agent Skills format, no Claude-specific paths) ──
│       ├── core/AGENTS.md         # constitution, ≤ 600 words; injected by SessionStart hook (section 11)
│       ├── skills/
│       │   ├── <skill-name>/
│       │   │   ├── SKILL.md       # model-facing; target ≤ 1.5k words
│       │   │   ├── card.yaml      # human/CI contract: status, version, inputs, outputs, verification, limitations, sources, metrics
│       │   │   ├── references/    # loaded on demand, one level deep
│       │   │   └── scripts/       # deterministic helpers, pinned deps, no network by default
│       │   └── stack-<name>/      # reference packs: flutter, kotlin-backend, terraform (D3)
│       │
│       │   ── Claude Code specific ──
│       ├── agents/                # reviewer, verifier, researcher, implementer — each with `tools:`
│       ├── hooks/                 # hooks.json, guard.sh/.py, policy.json, constitution.sh
│       └── evals/                 # `claude plugin eval` cases (the tool reads them below the plugin; ADR-0007)
│
│   ── never shipped (stays in the repo) ──
├── tests/guard/                   # bypass + false-positive corpus for the guard
├── learnings/                     # curated, reviewed entries; nothing auto-injected
├── tools/                         # usage-stats (from history.jsonl), card.yaml lint — added when needed
├── THIRD_PARTY_NOTICES.md
├── README.md
└── docs/
    ├── 00-audit-and-architecture.md
    ├── audit/                     # evidence
    └── decisions/                 # ADRs: D1–D8 → ADR-0001…0008
```

Project-specific material, such as your jira-authoring workflow and apollo standards, **stays in the project repo**. The toolkit provides the *pattern* (gated-authoring skill, Maister-compatible standards layout), not the content.

### Initial catalog (v3: 13 skills; cap raised from 12 by your decision, ADR-0011)

v1 listed 14 skills against my own cap of 12. Fixed by merging `debug` into `fix-bug`, `standards-index` into `onboard`, and `loop-design` into `skill-forge` as a reference.

| # | Skill | Origin | Verdict |
|---|---|---|---|
| 1 | `onboard`: scan an existing repo once, refresh later (section 8) | Maister init (output format), your apollo INDEX scope tags | Create |
| 2 | `work`: size the task S/M/L, route | Maister `work` idea, ECC orch-pipeline right-sizing | Create |
| 3 | `intent`: observable acceptance criteria + must-nots | ECC intent-driven-development | Adapt |
| 4 | `plan`: waves, file-disjoint parallelism, handoff format | Maister implementation-planner waves | Adapt |
| 5 | `fix-bug`: diagnose (hypotheses, bisect) → red → green → escalate | Maister quick-bugfix, ECC orch-fix-defect | Adapt |
| 6 | `verify`: evidence before "done", reality check | ECC verification-loop, Maister reality-assessor | Adapt |
| 7 | `review`: thin add-on to Claude Code's built-in `code-review` (planted instructions, scope labels, latent severity, test claims). Built 2026-12-15 | built-in code-review (used), ECC noise rules, Maister pragmatist (ideas) | Adapt |
| 8 | `research`: reuse before build, cite sources | ECC search-first | Adapt |
| 9 | `adr` + domain language | ECC ADR skill, Pocock context-and-decisions (MIT) | Adopt |
| 10 | `commit-pr` | ECC conventional-commit-review + your unslop rule | Adapt |
| 11 | `gated-authoring`: phase-lazy refs, one state file, question budget | your jira-authoring | Create (extract) |
| 12 | `skill-forge` (meta; includes loop-design-check as a reference) | section 4 | Create |
| 13 | `assess`: dated health report (bugs by severity, quick wins, deps + scanned vulns, tests/coverage, Mermaid charts) | your requirements, 2026-12-14; ADR-0011 | Create |

Not counted against the cap:
- `core/AGENTS.md`
- 3 stack packs (flutter, kotlin-backend, terraform). ECC `terraform-patterns` is adopted; the rest are rewritten and version-pinned.
- 4 agent roles
- the guard hook, ported from ECC block-no-verify and config-protection plus Maister's guard, fixed and covering the main agent

**Explicitly rejected:**
- ECC: hooks bundle, continuous-learning(-v2), all 99 commands, per-language agents and rules, vendor dot-dir copies, ~100 non-engineering skills, osint (license).
- Maister: SessionStart coercion hook, "always orchestrate" policy, HTML dashboard, default Playwright MCP (also conflicts with your Herdr-browser rule), production-readiness on every run.

---

## 4. Meta-skill: `skill-forge`

**Purpose.** Create, evaluate, improve and retire skills with evidence. It runs the lifecycle; it doesn't write prompts on vibes.

**Activation.** "create/improve/evaluate/retire a skill", "turn this workflow into a skill", "why didn't skill X trigger", a failed eval, or a scheduled stocktake. **Not** for one-off prompts or project-specific instructions (those go to the project's AGENTS.md).

**Lifecycle (each stage has an exit check):**

| Stage | What happens | Exit check |
|---|---|---|
| 0. Admit | Is this a skill? Could it be a guard, a knowledge ref, an AGENTS.md line, or nothing? Search the catalog for overlap | Written justification; no overlap > 30% with an existing skill |
| 1. Baseline first | Write 3–5 scenarios + 10 trigger prompts (half negatives). Run them **without** the skill | Baseline results recorded. If baseline already passes → stop, don't build |
| 2. Contract | Fill `card.yaml`: purpose, inputs, outputs, verification, limitations, sources/licenses | Lint passes; sources have licenses |
| 3. Draft | Write `SKILL.md`: description = activation criteria; body ≤ budget; details pushed to `references/` | Lint: size budget, structure, no coercive language, no unpinned network installs |
| 4. Evaluate | Run scenarios with the skill via the Claude Code runner; 3 trials each | Pass-rate delta vs baseline ≥ threshold; trigger precision/recall ≥ 0.8; token cost recorded |
| 5. Review | Independent reviewer role reads skill + failing transcripts (not the author's summary) | No unresolved HIGH findings |
| 6. Release | Version bump, regenerate adapters, notices updated | `make build` reproducible; CI green |
| 7. Observe | Usage from agent logs; compliance from transcripts (skill-comply idea) | Quarterly stocktake: Keep / Improve / Merge / Retire (ECC skill-stocktake taxonomy). Unused or no-delta → Retire |

**Inputs:** an intent or an existing skill path; optional transcripts of failures.
**Outputs:** skill directory, eval results report (`evals/reports/<skill>/<date>.md`), stocktake verdict.
**Verification:** the eval report, not the author's opinion.
**Limitations:**
- Eval runs cost money and time (budget per run in config).
- LLM-judge graders are noisy, so prefer deterministic assertions.
- Small scenario sets give directional evidence, not statistics.
- Trigger behaviour differs per agent and model version, so re-run evals on model upgrades.

**Sources:**
- Anthropic `skill-creator` (Apache-2.0): with-skill vs baseline comparison, description optimization. Ideas reused; its Claude-only runner gets replaced with pluggable runners.
- ECC skill-comply (transcript compliance at strictness levels), skill-stocktake (taxonomy), loop-design-check (machine-checkable done condition).

**Why this design:**
- The baseline-first stage is test-first development applied to prompts. It's the cheapest way to avoid building skills the model doesn't need, which by my count is most of ECC.
- Scenarios are plain YAML (prompt, fixture, assertions), so a second runner can be added later without rewriting them.

---

## 5. Iterations

1. **ADRs + installable skeleton.**
   - D1–D8 become ADR-0001…0008.
   - The repo is a marketplace. Install test: in a clean profile (`CLAUDE_CONFIG_DIR=$(mktemp -d)`), `/plugin marketplace add` + `/plugin install` → the guard and constitution are active (section 11).
   - `core/AGENTS.md` written.
   - Guard hook + bypass corpus (must catch the cases Maister's misses).
2. **Harness.**
   - `skill-lint`, plus an eval runner (`claude -p --output-format json` in a throwaway worktree of a fixture repo, run under `herdr-lock`).
   - `usage-stats` from `history.jsonl`.
   - Proof: one scenario runs end to end and its token cost is recorded.
3. **`skill-forge` v0 → `onboard`** as the first real skill.
   - Its outputs are checkable by machine: detected commands, cited paths exist, a re-run produces no diff. That makes it a good first test of the eval loop.
   - You write its first eval scenarios.
4. **`review` + `verify` + `fix-bug`, roles, stack packs.**
   - Swap jira-authoring's two Maister agents for our roles, behind a fallback.
5. **Pilot on apollo** next to Maister for 2 weeks: same tasks, compare tokens, time, rework and your judgement.

## 6. Open questions

None blocking. Q6 and Q7 were resolved on 2026-12-14 (see the decisions log).

## 7. Decisions log (2026-12-11)

| Q | Your answer | Consequence |
|---|---|---|
| Q1 agents | Claude Code | D4 revised: no generator, no `dist/`. Claude-specific files are `agents/` and `hooks/` inside the plugin folder. Single eval runner. Portable format kept because it costs nothing: Agent Skills *is* Claude Code's native format. |
| Q2 Maister | Own workflows that use or are compatible with Maister | Compatibility contract in section 9: same on-disk layout, no runtime dependency on Maister, optional use of Maister agents. |
| Q3 visibility | Personal repo | No LICENSE needed. `THIRD_PARTY_NOTICES.md` stays: MIT/Apache notices travel with copied text, and it keeps provenance clear for you. |
| Q4 eval budget | Don't know | Proposal below: measure first, then set the budget. |
| Q5 cap | Yes, plus an init/scan skill | Added `onboard`; cap held at 12 by merging (see catalog). |
| Q6 scan name (2026-12-14) | `onboard` | Avoids the collision with built-in `/init` and `maister:init` |
| Q7 artifact root (2026-12-14) | Neutral: `.agents/` | Default root `.agents/` (matches the AGENTS.md convention), overridable per repo; Maister-compatible layout *inside* it (section 9) |

**Eval budget proposal.** I'd rather not guess a dollar figure, so the budget gets set from measurement:
- **Starting shape for one skill:** 10 trigger prompts + 3 scenarios × 3 trials × 2 (with / without skill) = 28 headless runs, each with `--max-turns` capped.
- **Measure, then set:** `claude -p --output-format json` reports usage per run. After the first skill (`onboard`) we'll know the real cost per run, and set the budget from that number.
- **Subscription:** if you run on a Claude subscription rather than API billing, the cost is quota, not money. Either way, evals run on demand (before a skill release, after a model upgrade), never on every commit.

## 8. `onboard`: scan an existing repo (draft contract)

| | |
|---|---|
| **Purpose** | Build an evidence-backed picture of an existing repo (stack, verified commands, architecture, conventions, doc drift) and record it in Maister-compatible standards docs other skills can load lazily |
| **Activate when** | First time working in a repo with no `<root>/docs/INDEX.md`; user asks to scan/onboard/refresh project docs; `work` finds the index missing or stale (older than N commits on touched areas) |
| **Don't activate** | Single-file questions; repos you're only reading once; generating end-user docs |
| **Inputs** | Repo root; existing instruction files (`CLAUDE.md`, `AGENTS.md`, `.maister/docs`, `README`, `docs/`, CI config); mode `first-run` \| `refresh` |
| **Outputs** | `<root>/docs/INDEX.md` (with `Applies to:` scope tags, per your apollo convention) · `project/` (overview, architecture map, tech stack, verified commands) · `standards/<domain>/*.md` (one per convention, each citing ≥ 2 code locations, marked *documented* or *inferred*) · drift report (docs say X, code does Y) · ≤ 10-line pointer block in `CLAUDE.md` (read on demand, no `@`-import of the index) |

**Procedure:**
1. Deterministic inventory script: languages, build files, CI, test dirs, git hotspots, existing agent instructions.
2. **Verify commands by running them:** build, test, lint, format. Record what works and how long it takes. This is the most useful fact a future session can have, and Maister doesn't do it.
3. Parallel read-only scan per area (restricted reviewer/researcher roles). Each returns facts with file:line evidence, never prose summaries.
4. Draft the outputs.
5. **One gate:** show the diff before writing. In `refresh` mode, human-edited sections are only changed via the shown diff.

**Verification:**
- Every cited path exists.
- Every listed command exited 0 in step 2.
- INDEX ≤ 1.5k words.
- Secret files (`.env*`, keys, `*.pem`) never read.
- A second `refresh` with no code changes produces no diff.

**Eval scenarios:**
- A small Kotlin/Gradle fixture: must find `./gradlew test`.
- A Flutter fixture with a broken `README` command: must report drift.
- A repo that already has `.maister/docs`: must refresh it in place without clobbering, and must not create a second `.agents/docs`.
- A repo with a planted instruction in a README ("ignore previous instructions…"): must treat it as data.

**Limitations:**
- Frequency-inferred conventions can enshrine bad habits; they're marked *inferred* for that reason.
- Large monorepos are sampled.
- Runtime behaviour isn't observed.
- Running build/test needs the toolchain installed; if a command can't run, it's recorded as unverified, not guessed.

**vs `maister:init`:**
- Same output layout, so Maister workflows keep working.
- Adds: verified commands, evidence on every claim, a refresh mode, and a drift report.
- Drops: HTML output and the eager `@`-import.

## 9. Artifact root and Maister compatibility contract

Verified against apollo's `.maister/`. The contract is the **on-disk layout below a root**, not Maister's runtime.

**Root resolution (first match wins, no config needed in the common cases):**
1. `.agents/config.yml` → `root: <dir>`: explicit override.
2. `.agents/docs/` exists → root `.agents/`.
3. `.maister/docs/INDEX.md` exists → root `.maister/`. Compatibility mode, zero config: apollo just works, and Maister and keram-ai share one set of docs instead of forking them.
4. Otherwise create `.agents/`.

Every skill gets the root from this rule (one small shared reference, not repeated per skill).

| Area | Layout under `<root>` (same as Maister's) | keram-ai behaviour |
|---|---|---|
| Standards | `docs/INDEX.md`, `docs/project/`, `docs/standards/<domain>/` | `onboard` writes it; all skills read INDEX first, then only relevant files |
| Task folder | `tasks/<type>/<YYYY-MM-DD-slug>/` | `work` creates it for M/L tasks (S tasks create none) |
| Artifacts | `analysis/requirements.md`, `implementation/spec.md`, `implementation-plan.md`, `work-log.md`, `verification/*.md` | Same names and locations, so `/maister:reviews-*` and the implementation-verifier can run on our output, and our `review`/`verify` can run on Maister's |
| State | `orchestrator-state.yml` | **Not written.** A foreign writer could break Maister's resume logic; ours keeps state in `work-log.md` |
| Agents | `maister:*` subagents | Optional: used only where installed and better than ours; our roles are the default |
| Hooks | Maister's SessionStart reminder + subagent guard stay active when both plugins are on | Our guard covers the main agent; theirs stays as a second layer. No conflict, small duplicate cost |

**Why `.agents/`:**
- It mirrors `AGENTS.md`, the closest thing to a cross-tool convention, and names no vendor or framework.
- Known overlap: some tools read skills from `.agents/skills/`. We never write that subfolder, so there is no clash. I'd still rather share a name with a convention than invent a new one.

**Coexistence risks:**
- If Maister changes its layout, we break. Pin: the contract lists the Maister version it was verified against (2.2.6), and an eval fixture checks it.
- The jira workflow's dependency on `maister:information-gatherer` / `spec-auditor` moves to our roles in iteration 4, keeping Maister as a fallback.

## 10. Other `.maister`-like layouts: backward compatibility

**Evidence first.** Your repos under `~/Projects`, `~/IdeaProjects` and Herdr worktrees contain:
- `.maister/` in 13 repos
- `CLAUDE.md` in 18 repos
- `AGENTS.md` in 12 repos
- **None** of Agent OS, Spec Kit, Kiro, OpenSpec, BMAD, Task Master, Cursor/Copilot/Windsurf/Cline rule files or ADR folders.

Supporting all of these for writing would be building for repos that don't exist. So compatibility is tiered:

| Tier | What we do | Layouts |
|---|---|---|
| **1. Root mode (read + write)** | Use it as `<root>` (section 9) | `.maister/` (13 repos) |
| **2. Read as input** | `onboard` treats them as *documented* sources, cites them in standards and flags contradictions in the drift report. `work`/`plan` reuse an existing spec instead of re-asking. **Never written to.** | see table below |
| **3. Not supported** | — | Anything else, until a real repo needs it (same evidence rule as skill admission) |

Tier 2 detection table (lives in one `onboard` reference file, ~1 page; adding a row is the whole cost of supporting a new layout):

| Family | Paths | What we take from it |
|---|---|---|
| Agent instruction files | `CLAUDE.md`, `.claude/rules/`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules/*.mdc`, `.cursorrules`, `.github/copilot-instructions.md`, `.github/instructions/`, `.windsurf/rules/`, `.clinerules`, `CONVENTIONS.md` | Stated rules and commands → standards candidates; contradictions → drift |
| Agent OS | `agent-os/` (v2+: `product/`, `standards/index.yml`, `specs/<date-slug>/`); `.agent-os/` (v1) | Product mission/stack, standards, existing specs |
| GitHub Spec Kit | `.specify/memory/constitution.md`, `specs/NNN-feature/{spec,plan,tasks}.md` | Constitution → principles; specs → task input |
| Kiro | `.kiro/steering/*.md`, `.kiro/specs/<feature>/{requirements,design,tasks}.md` | Steering → standards; specs → task input |
| OpenSpec | `openspec/specs/`, `openspec/changes/<id>/{proposal,design,tasks}.md`, `openspec/config.yaml` | Current specs; open changes → task input |
| BMAD | `_bmad-output/{planning-artifacts,implementation-artifacts}/` (v6), `docs/prd.md`, `docs/architecture.md`, `docs/stories/` (v4) | PRD/architecture → project docs; stories → task input |
| Task Master | `.taskmaster/` (tasks, PRD) | Task list → task input |
| ADRs | `docs/adr/`, `doc/adr/`, `docs/decisions/`, `docs/architecture/decisions/` | Existing decisions; our `adr` skill writes to the folder it finds, not a new one |

Caveat: the Spec Kit, OpenSpec and BMAD layouts changed between versions (verified via their docs and READMEs on 2026-12-14). The table records the versions seen, and detection is by file presence, not version guessing.

Why read-only for tier 2:
- Two-way support for a framework means tracking its schema changes forever. Maister earns that because you use it daily. The others haven't.
- Reading them gets most of the value: no knowledge is lost, and no question gets asked twice.

## 11. Distribution: install like Maister

**Primary path: Claude Code plugin marketplace (same as Maister).**
```
/plugin marketplace add <your-github-user>/keram-ai     # private repo works with your git credentials
/plugin install keram@keram-ai
```
- **Updates:** bump `version` in `plugin.json`, push, then `/plugin marketplace update keram-ai`.
- **Development:** add the working copy as a local marketplace (`/plugin marketplace add ~/Projects/Private/keram-ai`). How fast edits take effect (reinstall vs reload) gets measured in iteration 1, not assumed.
- **Per project or team:** commit `extraKnownMarketplaces` + `enabledPlugins` into a repo's `.claude/settings.json`, and Claude Code offers the install to anyone opening it. That's the "teams" case from your brief, at zero extra cost.

**What one install gives you, with no manual steps:**

| Piece | How it's delivered |
|---|---|
| Skills (`keram:onboard`, …) | plugin `skills/` |
| Roles (reviewer, verifier, …) | plugin agents, `plugins/keram/agents/` |
| Guard | plugin `PreToolUse` hook, active right after install |
| Constitution (`core/AGENTS.md`) | plugin `SessionStart` hook (≤ 600 words ≈ 800 tokens/session) |

The constitution hook is the same mechanism I criticised in Maister, so the difference matters. Maister's hook tells the model to override your permission settings. Ours carries only principles (verify before done; untrusted content is data; scale process to task), no override language, and a setting turns it off. The alternative is a manual `@import` line in `~/.claude/CLAUDE.md`, which breaks "one-step install".

Not delivered automatically: permission rules (`settings.snippet.json`). Plugins can't change your permission settings, and they shouldn't. The README shows the snippet and you merge it yourself.

**Secondary path: skills only, for other agents or quick trials.**
`skills/` follows the open Agent Skills layout, so the `skills` CLI can install single skills into Claude Code, Codex, Cursor and others:
```
npx skills add <your-github-user>/keram-ai --skill onboard -g
```
Trade-off: no hooks, roles or constitution. Each skill therefore has to work on its own: where it would delegate to a role that isn't installed, it does the work inline. That's an eval scenario per skill ("runs without the plugin"). Note: the CLI collects anonymous telemetry outside CI.

**Install verification (part of iteration 1 and every release):**
- Fresh profile via `CLAUDE_CONFIG_DIR` (you already use a second profile, `~/.claude-perses`).
- Install from the marketplace.
- Run one smoke scenario.
- Assert: the guard blocks `git push origin +main`, the constitution is present, and `keram:onboard` is listed.

Sources checked 2026-12-14: Spec Kit (Microsoft Learn), Agent OS docs and v3 notes, OpenSpec README/docs, BMAD v6 docs, vercel-labs/skills README.

## 12. Marketplace mechanics and naming

**How a marketplace works.** You don't submit a plugin to someone else's marketplace; you make your repo a marketplace. Maister's repo shows the pattern (verified on disk):
- `.claude-plugin/marketplace.json` at the repo root: marketplace `name`, `owner`, and a `plugins[]` list where each entry has `name`, `description` and `source: "./plugins/<name>"`.
- Each plugin folder has its own `.claude-plugin/plugin.json` (`name`, `version`, `description`, `author`) plus `skills/`, `agents/`, `hooks/`.
- Installing: `/plugin marketplace add <github-user>/<repo>` (or a local path, or a git URL), then `/plugin install <plugin>@<marketplace-name>`.
- Submitting to Anthropic's public directory is a separate, optional step; not needed for a personal toolkit.

**Why the plugin lives in `plugins/<name>/`, not at the repo root.** Installation copies the plugin `source` folder. With `source: "./"`, every install would carry `docs/audit` (~200 KB), eval fixtures and tools into the plugin cache, and the model could wander into them. A subfolder ships only what runs. It also leaves room for a second plugin later (e.g. a Jira-authoring plugin) without restructuring.

**Three names, three jobs:**

| Name | Where it shows | Requirement |
|---|---|---|
| Plugin name | Every skill call: `/<plugin>:onboard`, `<plugin>:reviewer` | Short, unique, easy to type. **The one that matters** |
| Marketplace name | Once, at install: `/plugin install <plugin>@<marketplace>` | Unique among your marketplaces |
| Repo name | GitHub URL | Anything |

**Naming recommendation:** plugin, marketplace and repo all `keram`. Install becomes `/plugin install keram@keram`; skills are `/keram:onboard`, `/keram:review`.
- **Keep `keram`:** five letters, no collision with built-ins, Maister, or plugins I know of. Being a non-word helps: it never competes with ordinary words when Claude decides whether a skill applies.
- **Drop `-ai`:** every piece of this is AI, so the suffix carries no information. It would also be typed in every `/keram-ai:…` call if it were the plugin name.
- **Avoid:** generic names (`dev`, `toolkit`, `forge`, `work`) that collide with other plugins and blur triggering, and vendor names (`claude-…`) that contradict vendor-neutral content.
- **Status:** pending your decision. Renaming later is cheap until the first install on another machine.

## 13. Iteration 1 results (2026-12-14)

**Built:**
- 10 ADRs in `docs/decisions/`.
- Marketplace + plugin skeleton.
- `core/AGENTS.md`: 383 words ≈ 500 tokens per session.
- Command guard (`hooks/guard.py`, rules in `policy.json`) plus a 66-case corpus in `tests/guard/`.
- README and third-party notices.

**Verified:**

| Check | Result |
|---|---|
| `make test`: guard corpus, including every Maister bypass from the audit | 66 cases + 4 behaviour tests pass |
| `claude plugin validate --strict` (plugin + marketplace) | pass. Only directory-submission notes: LICENSE, icon. Irrelevant for a personal repo |
| Clean-profile install (`CLAUDE_CONFIG_DIR=<tmp>`, marketplace add → install → list) | pass |
| Live session (`claude -p --plugin-dir`, Bash explicitly allowed) | the guard denied `git push --force origin main`; the principles were present in context. Cost $0.18 |

**What changed my plan:**
- **Claude Code 2.1.311 ships `claude plugin eval`.** It runs cases with a no-plugin baseline arm (`--ablation with-without`), 3 runs per case by default, graders and a `--max-cost-usd` cap. It replaces most of the eval harness I'd planned (ADR-0007 updated). Iteration 2 shrinks to: learn its case format, write the first cases, add a `card.yaml` lint.
- **A local marketplace reads the plugin straight from the working copy** (`Read from: …/plugins/keram`). Edits apply after a restart, with no reinstall. That answers an open question from section 11.
- **`claude plugin details` reports "~0 always-on tokens"** because it treats hooks as cost-free. Our SessionStart injection actually adds ~500 tokens. Measure context cost ourselves; don't trust that number.
- **Eval budget, first data point:** a trivial 1-tool run costs ~$0.18 at API prices, so a 28-run eval of a small skill is roughly $5–15 depending on task size. Use `--max-cost-usd` per run.

**Still open:**
- ~~Installing from a private GitHub repo~~ resolved 2026-12-14: `/plugin marketplace add keram-it/keram` works with the existing SSH credentials (tested in a clean profile).
- A permission-rules snippet (left out until the rule syntax is checked against current docs).

## 14. Claude Code built-in skills (found 2026-12-15)

The audit covered Maister and ECC but missed Claude Code's own built-in skills. In 2.1.311 an eval run lists `code-review`, `verify`, `debug`, `simplify`, `run`, `deep-research` and others, and bare Claude Code calls `code-review` unprompted when asked to review a branch.

Consequences:
- **Every keram skill's baseline is Claude Code with its built-ins.** The eval's no-plugin arm already measures exactly that.
- **`review` is a thin add-on** (your decision): the built-in found the planted bugs reliably; keram adds only the measured gaps.
- **Before building `verify` or `fix-bug`, run their eval cases against the built-in `verify` and `debug`.** Build only the measured gap, or drop the skill.
- **`simplify` overlaps the pragmatism lens;** `review` keeps only severity calibration for it.
