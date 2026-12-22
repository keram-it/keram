# Maister 3.1 vs Keram 0.5: review and recommendations

Date: 2026-12-21 · Maister reviewed at `2e432e7` (3.1.0, 2026-12-05) · Keram at `767f0b4` (0.5.0-dev).
Goal (yours): work like Maister, with **more control for you**, and everyday product and dev work that is **high quality, token-friendly, user/dev-friendly and AI-friendly**.

## 1. Bottom line
- **Maister 3.x is now a workflow engine.** It has graph definitions, checkpoints the engine enforces with "revise", a live dashboard, HTML explainers, mockups, spec audits, reviews sized to a project profile, and per-agent models. Its control model is excellent and its UX is the best I've seen in this space.
- **It got there by tripling in size,** from ~103k words at 2.2.6 to ~326k words plus ~42k lines of JavaScript, Node 20, and ~5,800 always-on tokens. It also still has the coercive SessionStart rules.
- **Keram's foundations are sound and lean:** deterministic gates, stale-evidence detection, guards, baseline evals, memory, and ~1,500 always-on tokens.
- **What Keram lacks is mostly Maister's control and visibility layer,** not its size.
- **Recommendation:** adopt about ten specific mechanisms (§4), each small and each closing a real gap. Don't adopt the engine itself. With those, Keram keeps the edge on tokens and AI-friendliness and catches up on control and UX.

## 2. Maister 3.1 in facts

| Area | Maister 3.1 |
|---|---|
| Size | 27 skills, 29 agents, ~326k words (`workflow-engine` alone 106k, `mockup-studio` 26k, `docs-manager` 16k), ~42k lines of `.mjs`, Node 20 required |
| Always-on | ~5,800 tokens, plus a SessionStart hook injecting ~600 words of rules into every session ("MUST… regardless of permission mode", "the cost of a subagent is no reason") |
| Workflows | development, research, performance, migration, product-design and mockup-studio as YAML graphs (`development.yml`: 15 steps, 10 gates), each with Markdown step prose and a generated Mermaid diagram. Custom workflows and overlays in `.maister/workflows/`, plus a `workflow-author` skill |
| Control | **The engine refuses a gate answer no person gave:** a PostToolUse hook records who answered each question (`person` / `host` / `none`). Every document gate offers **revise → back to the step, with a note** (max 10). Questions per finding: the proposed change, the alternatives, "accept the risk", a recommendation and the evidence |
| Quality | **Every specification audited** by an independent agent before you approve it. Verification runs the full suite, lint, types and build, plus **three reviews** (spec conformance, code risk, simplicity) sized by a **project profile**. Obvious low-risk fixes are applied without asking (≤ 2 rounds), then it asks about the rest. Optional TDD red/green, mockups, browser checks, user docs |
| UX | `dashboard.html` live per run; **explainer pages** (spec, change, research, product: one question each, every figure sourced); a **mockup studio** grounded in your product's colours, fonts and layout; plain one-line checkpoints listing what was done, what's next, files to review, risks and who decided; a terminal display module; `--context` packs; `--design` and `--architecture` inputs; `--publish` (branch and PR, never merge) |
| AI-friendly | Node briefs print only the current step's facts; a post-compact reminder hook; per-agent model and effort config; agents stop the processes they start |
| Tests | linters, engine unit tests, a turn-cost benchmark. **No with/without-plugin behavioural evals** |

## 3. Head to head

| Criterion | Maister 3.1 | Keram 0.5 | Gap for Keram |
|---|---|---|---|
| **Control: gates enforced** | Engine graph, invalid transitions refused | `keram-state` gates per stage; `advance` refuses | even |
| **Control: approvals are really yours** | **Answer bound to a person** (hook) | `keram-state approve` can be called by the model; only prose forbids it | **big gap** |
| **Control: go back** | revise on every document gate | `reopen <stage>` exists (build); no revise option offered uniformly | medium |
| **Control: visibility** | live dashboard, explainers, terminal display | `keram-state show` (text); docs at the end of build only | **big gap** |
| Quality: spec or plan audited independently | always, before approval | build's plan review is self-review; product drafts have the reviewer agent | medium |
| Quality: reviews | 3 lenses, sized by project profile | develop: by risk; build: 5 lenses; no project profile | small (profile) |
| Quality: evidence | reports from runner agents | **evidence tied to the working tree; stale evidence fails the gate** | Keram ahead |
| Quality: proof the workflows help | none | **with/without-plugin evals** per workflow | Keram ahead |
| Quality: UI design | mockup studio, product design, quick design | none | **big gap for app work** |
| Tokens: always-on | ~5,800 + ~800 injected | ~1,500 | Keram ahead |
| Tokens: per run | engine prose + references (est. 20–40k orchestration) | hub + one stage reference at a time (~1–2k each) | Keram ahead (unmeasured) |
| Tokens: model per agent | configurable per kind, step or workflow | none (agents inherit) | medium |
| User/dev: entry and help | `/maister:work`, quick commands | `/keram:make`, `/keram:help`, depth | even |
| User/dev: memory across runs | standards-update records knowledge | `recall` over all runs, `.agents/` audit trail | even |
| User/dev: context inputs | `--context`, `--design`, `--architecture`, `--research` | none | small |
| AI-friendly: after compaction | post-compact reminder | none | medium |
| AI-friendly: coercion | still injects MUST rules every session | none, by design (ADR-0006) | Keram ahead |
| Safety | destructive-command hook (Bash) | guard + `gh` write rules + manual-only Jira/PR | Keram ahead |

## 4. Recommendations

### Adopt: control and visibility (highest value)

| # | Mechanism | How, in Keram terms | Effort |
|---|---|---|---|
| 1 | **Approvals bound to your answer** | A PostToolUse hook on AskUserQuestion writes the answer to the active run (`.answers.jsonl`, with question ids). `keram-state approve` refuses an action unless a matching answer by a person is on record. Closes the biggest control gap with deterministic code | M |
| 2 | **Revise at every confirmation** | Every confirm gate offers Confirm / Revise (with a note: back to that stage via `reopen`) / Stop, with a ceiling (5). Uniform wording in one shared policy | S |
| 3 | **Run dashboard** | `keram-state dashboard <run>` renders `dashboard.html` from `state.json` + `work.md`: stages, gates, decisions (who and when), open risks, findings ledger, evidence links. Generated by the script, so it costs **0 model tokens**. Re-rendered on each `advance` | M |
| 4 | **Explainer pages at each confirmation** | At build's product, architecture and plan gates, and at develop's finish: a one-page HTML explainer (diagrams, tables, sourced figures), linked from the gate question. Template plus a small `explainer` reference | M |
| 5 | **Post-compact resume** | SessionStart (matcher `compact`) hook: if a run is active, print run id, stage, pending gate and the next step, in about 60 words. No coercion | S |

### Adopt: quality

| # | Mechanism | How | Effort |
|---|---|---|---|
| 6 | **Independent audit before you confirm** | Build: an auditor agent checks `architecture.md` and `plan.md` against the request, research and codebase before stages 2 and 3 are shown to you. It fixes the obvious and turns real choices into questions. Develop: the same for `plan.md` at standard and complex | S–M (reuse requirements-reviewer pattern) |
| 7 | **Project profile** | `.agents/config.yml` `project:` (type: mobile app / CLI / service / library; data sensitivity; platforms; release channel), written by `init`. Reviewers and testing read it, so a CLI isn't asked for rate limiting and a mobile app gets emulator tests | S |
| 8 | **Model and effort per agent** | Frontmatter `model:` defaults (reviewers and auditors strong, clerical agents cheaper), overridable in `.agents/config.yml` `agents:`. Saves tokens where it doesn't cost quality | S |
| 9 | **UI mockups for app work** | In build's architecture stage, for products with a UI: HTML mockups of the 3–5 most frequent screens, phone-framed, light and dark, grounded in any existing design. Confirmed with the architecture, and used as references in implementation and tests. A lean version of Maister's studio (one reference, no new engine) | M |

### Adapt: convenience

| # | Mechanism | How | Effort |
|---|---|---|---|
| 10 | Context inputs | `--context PATH` on build, develop and research: files copied into the run and read as background at every stage | S |
| 11 | Optional auto-fix | Maister fixes "obvious, low-risk" findings without asking. **That conflicts with your "I decide" rule,** so offer it as a per-run choice in the decision table ("Fix obvious ones automatically: off (default) / on"), recorded as a decision | S |

### Don't adopt (and why)

| Maister feature | Why not |
|---|---|
| The workflow engine (YAML graphs, 106k-word skill, Node runtime) | `keram-state` + `gates.json` already enforce stages and gates. The engine's extra power (graphs, sub-runs, custom workflows) costs ~40k lines of code and per-run tokens. Revisit only if you need custom workflows per project |
| Custom workflows, overlays, `workflow-author` | Not needed for a personal toolkit; edit Keram instead |
| Coercive SessionStart rules | Against ADR-0006; costs tokens every session; enforcement belongs in code (#1) |
| Copilot CLI support | Claude Code only (ADR-0004) |
| Full mockup studio (26k words), docs-manager (16k) | The lean versions (#9, `onboard` + `recall`) cover the value |
| `--publish` (auto branch, push and PR) | You decided PRs are manual |

## 5. Proposed order

| Step | Items | Why first |
|---|---|---|
| A | #1 approvals bound to answers, #5 post-compact resume, #2 revise | Control: the thing you asked for most. Small, deterministic, testable |
| B | #3 dashboard, #4 explainers | Visibility at every gate; dashboard at zero token cost |
| C | #6 audit before confirm, #7 project profile, #8 model per agent | Quality up, tokens down |
| D | #9 mockups, #10 context, #11 optional auto-fix | App-work polish |

Each step ships with tests (`keram-state` and hooks), an eval where behaviour changes, and a short result note here.

## 6. Decisions for you
1. **Approve this list as the plan,** or cut or add items.
2. **Auto-fix (#11):** off by default (my recommendation, matches "I decide"), or on like Maister?
3. **Mockups (#9):** worth it for your Flutter app now, or later?
4. **Dashboard location:** in the run folder (committed with `.agents/`, recommended), or kept out of git?

## 7. Implemented (2026-12-22, all four steps; your defaults: auto-fix off, dashboard committed, mockups included)

| # | Mechanism | Where |
|---|---|---|
| 1 | Approvals bound to your answers | `hooks/answers.py` (UserPromptSubmit + PostToolUse/AskUserQuestion), `keram-state approve` / `retry --grant` consume a fresh answer; ADR-0017; tests in `tests/state` (Approvals) |
| 2 | Confirm / Revise / Stop at every confirmation, max 5 revisions per stage | `policies/decisions.md` §Confirmation gates; `retry revise-<stage>` |
| 3 | Run dashboard | `keram-state` writes `dashboard.html` after every state change (`keram-state dashboard <run>` to force) |
| 4 | Explainers | `delivery/references/explainer.md`; build stages 1–3, develop finalize |
| 5 | Post-compact resume | `hooks/resume.py` (SessionStart, matcher `compact`) |
| 6 | Audit before you confirm | `agents/plan-auditor.md`; build stages 2–3, develop plan (complex) |
| 7 | Project profile | `.agents/config.yml` `project:`; written by init and build; used by review and testing |
| 8 | Model per agent | agent frontmatter defaults; override `agents.<name>.model` in config |
| 9 | UI mockups | `delivery/references/mockups.md`; confirmed with the architecture |
| 10 | `--context PATH` | build, develop, research |
| 11 | Optional auto-fix | build-review decision table; off by default |

Eval `build-new-project` after these changes (2 runs, $1.15): 1.00. Stage 1 writes `product-summary.md` and `product-explainer.html`, gives the explainer first, and stops for confirmation.
