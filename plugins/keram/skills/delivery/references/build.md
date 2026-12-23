# Build: from an idea to working, reviewed, tested and documented software

The user keeps full control: every stage ends with something they confirm or decide, and `keram-state advance` refuses to move on without it. Ask clarifying questions at any stage when the answer changes what you'd do (`P/policies/decisions.md`, at most 4 per call, each with a recommendation). A standing instruction to use your recommendations covers only small choices, never a stage's confirmation or a finding decision.

**Out of scope:** Jira and pull requests. Never run create-epic, split-epic, refine-epic, create-issue, review-pr or address-pr-feedback; they're manual commands. If the request asks for them, plan the stories locally, and name the commands in the final message.

**Requests that name more than Keram has:** if the request asks for a skill or tool that isn't available (for example a reverse-engineering skill), say so in stage 1 and say what you'll use instead. Never act as if it ran. Write documents where the request asks (for example `docs/research/…`, `docs/adr/`), and plan within the user's phases unless research shows a dependency that forces another order.

`keram-state` means `python3 "P/scripts/keram-state"`. Start: `keram-state init --workflow build --slug <product> --depth complex`. Resume with `--run`; go back to any stage with `keram-state reopen <run> <stage> --reason "…"`.

| # | Stage | Reference | Ends with |
|---|---|---|---|
| 1 | analyse | §1 | you confirm the product summary |
| 2 | architecture | §2 | you confirm the architecture |
| 3 | plan | §3 | you confirm the plan |
| 4 | plan-review | §4 | gaps resolved or accepted |
| 5 | implement | §5 | build, tests and lint ran |
| 6–7 | review | `H/references/build-review.md` | you decide every finding |
| 8 | fix | §8 | fixes recorded; re-review done |
| 9 | test | `H/references/build-test.md` | you decide every test finding |
| 10 | test-fix | §10 | fixes; re-review and re-test (on by default) |
| 11 | finalize | `H/references/build-docs.md` | interactive docs written |
| 12 | retro | §12 | your feedback recorded |

## Audits
Before stages 2 and 3 ask for confirmation, an independent `plan-auditor` agent (subagent type `keram:plan-auditor`; fallback: a general-purpose agent given `P/agents/plan-auditor.md`) audits the document against the request, `product-summary.md`, the decisions, the project profile, the research notes and the codebase. Apply each **obvious-fix**. Ask each **decision** with its options and recommendation (at most 4 per call). The confirmation question then lists what the audit fixed and what you decided, so the user confirms the audited document.

## 1. Analyse and research
- Follow `P/skills/research/references/research.md` and `P/skills/research/references/kickoff.md` inside this run: frame, gather cited sources, then analyse users, market, requirements, constraints, risks and options. Research the choices the request already makes too, for and against.
- Ask clarifying questions where the input is ambiguous and the answer matters.
- Write `product-summary.md` (one screen, quick to confirm):
  - **What we're building**, and for whom (3 sentences).
  - **MVP scope:** R-1, R-2, … as observable outcomes.
  - **Out of scope** for the MVP.
  - **Choices from your request,** each confirmed or flagged with evidence.
  - **Product and business decisions** taken, or still open.
  - **Assumptions.**
  - **Open questions.**
- Write `product-explainer.html` per `H/references/explainer.md`.
- Ask, giving the explainer and the run's `dashboard.html` first: **Confirm, this is what we build (Recommended)** / Revise (the user says what) / Stop (`P/policies/decisions.md` §Confirmation gates). On confirmation: record decisions as D-n, write the **project profile** to `.agents/config.yml` (`project:` type, platforms, data sensitivity, release channel; create the file if needed and show the user the lines), then `keram-state approve <run> confirm-product`, `keram-state gate <run> analyse product-confirmed passed`, advance.

## 2. Architecture
- Ask how it should be built where the choice is significant: stack details still open, module boundaries, storage and sync, integration approach, offline behaviour, security model. Give options with trade-offs, recommendation first.
- Write `architecture.md`:
  - C4 context and container diagrams (Mermaid);
  - the module and package layout;
  - the data model (ER diagram);
  - one sequence diagram per key flow;
  - extension points;
  - cross-cutting concerns (errors, logging, security, localisation, accessibility);
  - a decisions table (D-n).

  Offer ADRs for the significant decisions, in the repo's ADR folder.
- **UI mockups,** when the product has a user interface: follow `H/references/mockups.md` (3–5 key screens, confirmed together with the architecture).
- **Audit before you ask:** dispatch the `plan-auditor` agent on `architecture.md` (see §Audits). Apply its obvious fixes, ask its decisions, then:
- Write `architecture-explainer.html` per `H/references/explainer.md`.
- Ask, giving the explainer (and the mockups) first: **Confirm, this is how it's built (Recommended)** / Revise / Stop. Then `approve confirm-architecture`, gate `architecture architecture-confirmed passed`, advance.

## 3. Plan
- Record each requirement: `keram-state ac <run> add R-n --level parent --text "…"`.
- Slice the work vertically, per `P/skills/product/rules/slicing.md`. Slice 0 is the scaffold: the project skeleton, with build, test and lint working. Each later slice has 3–6 acceptance criteria tracing to R-n: `keram-state ac <run> add S<k>-AC-<m> --level child --parent R-n`.
- Write `plan.md`: a slice table (slice · goal · ACs → R-n · depends on · test approach), the testing strategy per level, the order and milestones, and the risks.
- `keram-state check <run> plan` must show full coverage. Ask questions if slicing raises any. **Audit before you ask:** dispatch the `plan-auditor` agent on `plan.md` (§Audits), apply its obvious fixes and ask its decisions. Write `plan-explainer.html` per `H/references/explainer.md`. Then ask, giving the explainer first: **Confirm the plan (Recommended)** / Revise / Stop. Then `approve confirm-plan`, gate `plan plan-confirmed passed`, advance.

## 4. Plan review
Compare `plan.md` and `architecture.md` with the original request, `product-summary.md`, the assumptions and the decisions:
- every request requirement maps to an R-n, or is explicitly out of scope;
- every R-n has slices and a test approach;
- the architecture supports every R-n and the choices from the request;
- assumptions are still plausible after the research;
- risks have mitigations;
- nothing in the plan contradicts a decision.

List each gap with its proposed fix and ask how to resolve it (at most 4 per call). Apply the answers to the plan or architecture; a change to a confirmed document is shown to the user again. Then `keram-state gate <run> plan-review gaps-resolved passed`, or `needs_approval` listing the gaps the user accepted, followed by `keram-state approve <run> gate:plan-review.gaps-resolved`. Advance.

## 5. Implement
Build slice 0 (the scaffold), then each slice in order, following `H/references/implement.md`: incremental, tests with or before the code, project conventions, and checks recorded as they run. Ask when something the plan didn't settle matters. Record each slice AC's test-level result: `keram-state ac <run> set S<k>-AC-<m> --status passed --command "<test cmd>" --exit-code 0` (or `failed` / `blocked` with the reason).

After slice 0, run the `onboard` skill once, so `AGENTS.md` or `.agents/docs` records the commands and conventions. After slice 1, show the user what works and how to try it, and continue unless they object.

When every slice is in, record `slices-implemented`, plus `build`, `tests` and `lint` with commands and exit codes, then advance.

## 6–7. Review and decide
Follow `H/references/build-review.md`: five reviewers in parallel, consolidation, and the decision table. The user decides every finding; blockers default to FIX. Gates: `review reviewers-ran passed`, then `findings-decided` passes once every finding has a decision. Advance.

## 8. Fix and re-review
Fix the FIX findings, updating tests, and record each change: `keram-state item <run> set F-<n> --change "<file:line or summary>"`. Re-run the affected tests and record `fix tests`. Then re-review per `build-review.md` §Re-review; new findings go through the decision table. When nothing decided FIX is open: `fix re-review passed`, advance.

## 9. Test
Follow `H/references/build-test.md`: every level the environment allows, evidence per requirement, findings prioritised with recommended fixes. The user decides, including whether to re-review and re-test after the fixes (both default yes).

## 10. Fix, re-review, re-test
Fix the FIX test findings and record the changes. Then, per the user's choices:
- **re-review** with the affected lenses plus lens C, then `test-fix re-review passed`, or `not_applicable --reason "user turned re-review off"`;
- **re-test** with the full suite (and end to end where it ran before), then `test-fix re-test passed --command … --exit-code 0`, or `not_applicable` with the reason.

New findings go back through the decision table. Advance.

## 11. Finalize
Follow `H/references/build-docs.md`: README, architecture with C4, sequence, ER and class diagrams, ADRs, a user guide with screenshots, a testing report, and the interactive `docs/index.html`. Ask the user to look at the page. Gate `finalize docs-written passed --artifact docs/index.html`. Then append `## Build result` to `summary.md`:
- what was built;
- how to run it;
- each R-n with status and evidence;
- decisions;
- known limitations;
- the deferred findings.

Gate `finalize summary-written passed --artifact <run folder>/summary.md`, advance.

## 12. Retrospective
Ask about the result, in one call:
1. **Product:** does it match what you wanted? (Yes / Mostly / No)
2. **Architecture and code:** are you happy with how it's built?
3. **Revisit a stage:** none, or which one (analyse, architecture, plan, implement, review, test, docs)?
4. **Anything to change** about the project's assumptions, or about this workflow?

Record the answers in `work.md` `## Retrospective`. Based on them:
- recommend concrete changes, to project assumptions (with their impact) or to the workflow (for example a gate to add or drop, or a default to flip);
- if the user picks a stage to revisit, run `keram-state reopen <run> <stage> --reason "<their answer>"` and continue from there.

Otherwise, `keram-state gate <run> retro feedback-recorded passed` and `keram-state finish <run> done`. Ask with AskUserQuestion: "Commit to `<branch>`?" Yes / No. Nothing is committed, pushed or published without the user's go-ahead. If the request asked for Jira items, name the manual commands (`/keram:create-epic`, `/keram:split-epic`) the user can run with `plan.md` as input. End with one next step: the first item `plan.md` left for later, as a ready command naming where it is planned (`Next: /keram:make <item> (plan.md)`).
