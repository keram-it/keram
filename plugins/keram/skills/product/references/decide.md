# Decide: settle the gaps with the user

**Goal:** every checklist area accounted for, every decision the draft depends on made by the user, and every remaining unknown written down as a question marked BLOCKING or NON-BLOCKING.

Follow `P/policies/decisions.md` for who decides and how to record it, and `SKILL.md` §Question budget for asking.

## 1. Re-anchor
Read `work.md` first. `## Decisions` is settled. Open questions from earlier runs keep their Q-n ids.

## 2. Walk the checklist
Use the project checklist (`product.checklist`) or `H/rules/checklist.md`. Give each item exactly one result:
- **covered:** the sources answer it; name the topic file or D-n.
- **decision needed:** BLOCKING when the answer would change the goal, scope, acceptance criteria or contracts; otherwise NON-BLOCKING.
- **`N/A — reason`:** with a one-line reason. Silence isn't an answer. Items sharing a reason share a row.

Write the table to `## Checklist` in `work.md`: `| # | Area | Result | Source / question |`.

## 3. Collect candidate questions
Gather, then merge into one decision area each:
- checklist items marked decision needed;
- disagreements research found (both sources named);
- duplicate matches: extend the existing issue, or create a new one?;
- ambiguities: where two competent engineers could read the input differently and both be reasonable;
- unstated cases: empty states, partial failure, retries, concurrent edits, slow or missing network, old data, permission edges;
- scope edges: what's deliberately not in this item;
- **an epic with two independently shippable outcomes:** propose two epics. Always BLOCKING;
- **an item too large for its type:** propose the cut. Always BLOCKING, because it changes scope.

**Separate facts from decisions.** If the code or docs can answer a question, look it up and record it as covered. Only decisions go to the user.

## 4. Split-mode questions
In split-epic, also settle what `split.md` needs before a proposal:
- the candidate increments, their order, and a one-line demo statement for the first;
- whether a major unknown needs a spike first, with its time-box and expected output;
- which teams have work in each increment;
- enablers, and the first increment that needs each;
- sizing doubts, recorded as NON-BLOCKING, never as invented estimates.

## 5. Ask
BLOCKING areas first. Bring a proposal, not a blank question. "Should this retry?" hands the work back. "A retry here could send two payments, so I'd keep it single-shot with a visible retry button" can be approved in one choice.
- **More than 4 NON-BLOCKING areas left:** show them as one table (Q-n · area · proposed answer · reason). Then ask one question: Accept all proposed defaults (Recommended) / Change some. Accepted defaults become D-n with source "user, accepted default".
- **"Need more info":** say what you'll look up, look it up, ask again.

## 6. Record
In `work.md`:
- `## Open questions`: `| Q-n | Severity | Question | Affected requirement | Status |`. Status is one of open, answered → D-n, deferred (NON-BLOCKING only), withdrawn.
- `## Decisions`: append-only, `| D-n | Decision | Rationale | Source |`.

## G2 — Blocking questions
Fires when a BLOCKING question is still open after asking. List them with their affected requirement, then ask:
- **Answer now (Recommended).**
- **Proceed with the affected items marked:** only on the user's explicit choice. Each affected requirement carries a `[BLOCKING]` open question in the draft (or in `work.md` for an epic). Record the choice as a D-n and run `keram-state gate <run> decide blocking-questions-resolved needs_approval --reason "Q-n open, user chose to proceed"`, then `keram-state approve <run> gate:decide.blocking-questions-resolved`. When the user pre-chose this in the request that started the run, don't ask again: approve with `--from-request "<their exact words>"`, quoting at least 12 characters of the request. If it exits 2, ask G2. In split-epic this doesn't lift the epic's readiness check.
- **Stop:** `keram-state finish <run> stopped --reason "answer Q-n"`.

With nothing BLOCKING open: `keram-state gate <run> decide blocking-questions-resolved passed`. Then `keram-state advance <run>`, and continue with `draft.md` (or `split.md`).
