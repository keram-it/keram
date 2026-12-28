# Build: from an idea to working, reviewed, tested and documented software

The user keeps full control: every stage ends with something they confirm or decide, and `keram-state advance` refuses to move on without it. Ask clarifying questions at any stage when the answer changes what you'd do (`P/policies/decisions.md`, at most 4 per call, each with a recommendation). A standing instruction to use your recommendations covers only small choices, never a stage's confirmation or a finding decision.

**Out of scope:** Jira and pull requests. Never run create-epic, split-epic, refine-epic, create-issue, review-pr or address-pr-feedback; they're manual commands. If the request asks for them, plan the stories locally, and name the commands in the final message.

**Requests that name more than Keram has:** if the request asks for a skill or tool that isn't available (for example a reverse-engineering skill), say so in stage 1 and say what you'll use instead. Never act as if it ran. Write documents where the request asks (for example `docs/research/…`, `docs/adr/`), and plan within the user's phases unless research shows a dependency that forces another order.

`keram-state` means `python3 "P/scripts/keram-state"`. Start: `keram-state init --workflow build --slug <product> --depth complex`. Resume with `--run`; go back to any stage with `keram-state reopen <run> <stage> --reason "…"`.

| # | Stage | Reference | Ends with |
|---|---|---|---|
| 1 | analyse | §1 | you confirm the product summary |
| 2 | scope | §2 | you confirm the finished-product scope and what must not break |
| 3 | architecture | §3 | you confirm each significant decision, then the architecture |
| 4 | design | §4, `H/references/mockups.md` | you confirm the style direction, then the mockups (not applicable without a UI) |
| 5 | plan | §5 | you confirm the plan |
| 6 | plan-review | §6 | gaps resolved or accepted |
| 7 | implement | §7 | you approve each slice after its demo; build, tests and lint ran |
| 8 | review | `H/references/build-review.md` | you decide every finding |
| 9 | fix | §9 | fixes recorded; re-review done |
| 10 | test | `H/references/build-test.md` | must-not-break and stranger test ran; you compare the built screens with the mockups; you decide every test finding |
| 11 | test-fix | §11 | fixes; re-review and re-test (on by default) |
| 12 | ship | §12 | a fresh judge's verdict; you decide its findings and confirm it's ready to ship |
| 13 | finalize | `H/references/build-docs.md` | interactive docs written |
| 14 | retro | §14 | your feedback recorded |

Every "you confirm" or "you approve" is its own question and its own answer: `keram-state approve` consumes one answer per approval (ADR-0017), so stops can't be merged into one question. Proof rules for every check (a check counts only after it has failed once, the receipt of what wasn't checked): `H/references/proof.md`.

## Audits
Before the architecture and plan stages ask for confirmation, an independent `plan-auditor` agent (subagent type `keram:plan-auditor`; fallback: a general-purpose agent given `P/agents/plan-auditor.md`) audits the document against the request, `product-summary.md`, the decisions, the project profile, the research notes and the codebase. Apply each **obvious-fix**. Ask each **decision** with its options and recommendation (at most 4 per call). The confirmation question then lists what the audit fixed and what you decided, so the user confirms the audited document.

## 1. Analyse and research
- Follow `P/skills/research/references/research.md` and `P/skills/research/references/kickoff.md` inside this run: frame, gather cited sources, then analyse users, market, requirements, constraints, risks and options. Research the choices the request already makes too, for and against.
- Ask clarifying questions where the input is ambiguous and the answer matters.
- Write `product-summary.md` (one screen, quick to confirm):
  - **What we're building**, and for whom (3 sentences).
  - **MVP scope:** R-1, R-2, … as observable outcomes.
  - **Out of scope** for the MVP.
  - **Choices from your request,** each confirmed or flagged with evidence.
  - **The moment:** one sentence for what makes someone want this.
  - **Product and business decisions** taken, or still open.
  - **Assumptions.**
  - **Open questions.**
- Write `product-explainer.html` per `H/references/explainer.md`.
- Ask, giving the explainer and the run's `dashboard.html` first: **Confirm, this is what we build (Recommended)** / Revise (the user says what) / Stop (`P/policies/decisions.md` §Confirmation gates). On confirmation: record decisions as D-n, write the **project profile** to `.agents/config.yml` (`project:` type, platforms, data sensitivity, release channel; create the file if needed and show the user the lines), then `keram-state approve <run> confirm-product`, `keram-state gate <run> analyse product-confirmed passed`, advance.

## 2. Scope: what a finished product needs
Go through `H/references/product-checklist.md` with the confirmed summary and write `scope.md` as it describes: the moment, the one thing that must not break and its kind, the R-n from the request, the R-n the checklist adds (each with how it'll be checked), and what's not needed with reasons.

Ask, showing `scope.md`: **Confirm this scope (Recommended)** / Revise (the user moves lines between in and out) / Stop. Most products end with 10–25 requirements; say how many came from the request and how many from the checklist. On confirmation: add the checklist's R-n to `product-summary.md` §MVP scope, record the must-not-break item as a D-n, then `approve confirm-scope`, gate `scope scope-confirmed passed`, advance.

## 3. Architecture
- **Decisions first, one stop.** List each significant choice still open (`P/policies/decisions.md`): stack details, module boundaries, storage and sync, integration approach, offline behaviour, security model. Ask them together (at most 4 per call; more calls if there are more), each with 2–3 options, trade-offs and your recommendation first. Record each answer as a D-n with the user as source. Then `approve confirm-decisions` (after the last call), gate `architecture decisions-confirmed passed`. Nothing in `architecture.md` may rest on a significant choice the user hasn't answered.
- Write `architecture.md`:
  - C4 context and container diagrams (Mermaid);
  - the module and package layout;
  - the data model (ER diagram);
  - one sequence diagram per key flow;
  - extension points;
  - cross-cutting concerns (errors, logging, security, localisation, accessibility);
  - a decisions table (D-n).

  Offer ADRs for the significant decisions, in the repo's ADR folder.
- **Audit before you ask:** dispatch the `plan-auditor` agent on `architecture.md` (see §Audits). Apply its obvious fixes; its decisions are new significant choices, asked before the confirmation as above. Then:
- Write `architecture-explainer.html` per `H/references/explainer.md`.
- Ask, giving the explainer first: **Confirm, this is how it's built (Recommended)** / Revise / Stop. Then `approve confirm-architecture`, gate `architecture architecture-confirmed passed`, advance.

## 4. Design
When the product has a user interface (project profile `type`: mobile-app, web-app, desktop, game), follow `H/references/mockups.md`. Two stops: the style direction (`approve confirm-direction`, gate `design direction-confirmed passed`), then the mockups (`approve confirm-mockups`, gate `design mockups-confirmed passed`). Without a UI, record both gates `not_applicable --reason "<type>: no user interface"`. Advance.

## 5. Plan
- Record each requirement: `keram-state ac <run> add R-n --level parent --text "…"`.
- Slice the work vertically, per `P/skills/product/rules/slicing.md`. Slice 0 is the scaffold: the project skeleton, with build, test and lint working. Each later slice has 3–6 acceptance criteria tracing to R-n: `keram-state ac <run> add S<k>-AC-<m> --level child --parent R-n`.
- Write `plan.md`: a slice table (slice · goal · ACs → R-n · depends on · test approach · mockup screen), the testing strategy per level, the order and milestones, and the risks. Logic that moves money, signs people in, decides access or can lose data gets its invariants next to its slice (`H/references/proof.md` §3). Slice 1 is the main job, thin and working end to end.
- `keram-state check <run> plan` must show full coverage. Ask questions if slicing raises any. **Audit before you ask:** dispatch the `plan-auditor` agent on `plan.md` (§Audits), apply its obvious fixes and ask its decisions. Write `plan-explainer.html` per `H/references/explainer.md`. Then ask, giving the explainer first: **Confirm the plan (Recommended)** / Revise / Stop. Then `approve confirm-plan`, gate `plan plan-confirmed passed`, advance.

## 6. Plan review
Compare `plan.md` and `architecture.md` with the original request, `product-summary.md`, the assumptions and the decisions:
- every request requirement maps to an R-n, or is explicitly out of scope;
- every R-n has slices and a test approach;
- the architecture supports every R-n and the choices from the request;
- assumptions are still plausible after the research;
- risks have mitigations;
- nothing in the plan contradicts a decision.

List each gap with its proposed fix and ask how to resolve it (at most 4 per call). Apply the answers to the plan or architecture; a change to a confirmed document is shown to the user again. Then `keram-state gate <run> plan-review gaps-resolved passed`, or `needs_approval` listing the gaps the user accepted, followed by `keram-state approve <run> gate:plan-review.gaps-resolved`. Advance.

## 7. Implement
Build slice 0 (the scaffold), then each slice in order, following `H/references/implement.md`: incremental, tests with or before the code, project conventions, and checks recorded as they run. Each slice's checks are shown failing once before they count (`H/references/proof.md` §1). Ask when something the plan didn't settle matters. Record each slice AC's test-level result: `keram-state ac <run> set S<k>-AC-<m> --status passed --command "<test cmd>" --exit-code 0` (or `failed` / `blocked` with the reason).

After slice 0, run the `onboard` skill once, so `AGENTS.md` or `.agents/docs` records the commands and conventions.

**A stop after every slice.** Use it yourself first, from a fresh start, as a stranger would, and fix what stops you. Then show the demo: what now works, how to try it (a command or URL; open UI in the user's browser panel if their instructions name one), screenshots in `evidence/screens/S<k>/` beside the mockup they follow, its ACs with status and evidence, deviations from the plan or mockups, and what wasn't checked. Ask: **Approve slice S<k> (Recommended)** / Revise (the user says what; fix it and show the demo again) / Stop. On approval: `keram-state approve <run> approve-slice:S<k>`, then commit only if the user's instructions allow it without asking (otherwise leave it for the end). Never start slice S<k+1> before S<k> is approved.

When every slice is in and approved, record `slices-implemented` and `slices-approved` (it checks one approval per slice), plus `build`, `tests` and `lint` with commands and exit codes, then advance.

## 8. Review and decide
Follow `H/references/build-review.md`: five reviewers in parallel, consolidation, and the decision table. The user decides every finding; blockers default to FIX. Gates: `review reviewers-ran passed`, then `findings-decided` passes once every finding has a decision. Advance.

## 9. Fix and re-review
Fix the FIX findings, updating tests, and record each change: `keram-state item <run> set F-<n> --change "<file:line or summary>"`. Re-run the affected tests and record `fix tests`. Then re-review per `build-review.md` §Re-review; new findings go through the decision table. When nothing decided FIX is open: `fix re-review passed`, advance.

## 10. Test
Follow `H/references/build-test.md`: every level the environment allows, the must-not-break check and the stranger test, evidence per requirement, a design comparison you confirm, and findings prioritised with recommended fixes. The user decides, including whether to re-review and re-test after the fixes (both default yes).

## 11. Fix, re-review, re-test
Fix the FIX test findings and record the changes. Then, per the user's choices:
- **re-review** with the affected lenses plus lens C, then `test-fix re-review passed`, or `not_applicable --reason "user turned re-review off"`;
- **re-test** with the full suite (and end to end where it ran before), then `test-fix re-test passed --command … --exit-code 0`, or `not_applicable` with the reason.

New findings go back through the decision table. Advance.

## 12. Ship: a fresh judge, then your call
Follow `H/references/proof.md` §5: judge rounds with a fresh agent each time, asking "is this ready to ship? be brutal", until a judge says SHIP or the `judge` loop limit is reached. Record each finding as `J-<n>` and decide it with the user through the decision table (`H/references/build-review.md`); fix the FIX ones before the next round (record each `--change`), and re-run the affected tests. A run with no findings at all records `ship judge-findings-decided not_applicable --reason "no findings"`. Record the last verdict as it was: gate `ship judge-verdict passed --reason "SHIP in round <n>"` or `passed --reason "NOT YET after <n> rounds: <what's left>"` (the gate records the verdict; your answer below decides).

Then the stop: show the last verdict, what's fixed, what's deferred, the must-not-break result and what wasn't checked. Ask: **Ready to ship, write the docs (Recommended when the judge said SHIP)** / Another judge round / Reopen a stage / Stop. Offer **Ready to ship** as recommended only after a SHIP verdict; after NOT YET, recommend another round or name what's left. On ready: `approve confirm-ship`, gate `ship ship-confirmed passed`. Advance. Nothing is deployed or published; that's an outward action the user starts.

## 13. Finalize
Follow `H/references/build-docs.md`: README, architecture with C4, sequence, ER and class diagrams, ADRs, a user guide with screenshots, a testing report, and the interactive `docs/index.html`. Ask the user to look at the page. Gate `finalize docs-written passed --artifact docs/index.html`. Then append `## Build result` to `summary.md`:
- what was built;
- how to run it;
- each R-n with status and evidence;
- the must-not-break result and the judge's last verdict;
- what wasn't checked;
- decisions;
- known limitations;
- the deferred findings.

Gate `finalize summary-written passed --artifact <run folder>/summary.md`, advance.

## 14. Retrospective
Ask about the result, in one call:
1. **Product:** does it match what you wanted? (Yes / Mostly / No)
2. **Architecture and code:** are you happy with how it's built?
3. **Revisit a stage:** none, or which one (analyse, scope, architecture, design, plan, implement, review, test, ship, docs)?
4. **Anything to change** about the project's assumptions, or about this workflow?

Record the answers in `work.md` `## Retrospective`. Based on them:
- recommend concrete changes, to project assumptions (with their impact) or to the workflow (for example a gate to add or drop, or a default to flip);
- if the user picks a stage to revisit, run `keram-state reopen <run> <stage> --reason "<their answer>"` and continue from there.

Otherwise, `keram-state gate <run> retro feedback-recorded passed` and `keram-state finish <run> done`. Ask with AskUserQuestion: "Commit to `<branch>`?" Yes / No. Nothing is committed, pushed or published without the user's go-ahead. If the request asked for Jira items, name the manual commands (`/keram:create-epic`, `/keram:split-epic`) the user can run with `plan.md` as input. End with one next step: the first item `plan.md` left for later, as a ready command naming where it is planned (`Next: /keram:make <item> (plan.md)`).
