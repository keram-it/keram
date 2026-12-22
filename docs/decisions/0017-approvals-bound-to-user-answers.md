# ADR-0017: Approvals are bound to answers the user actually gave

- Status: accepted
- Date: 2026-12-21

## Context
The Maister 3.1 review (`docs/02-maister-vs-keram.md`) found Keram's biggest control gap. `keram-state approve` could be called by the model on its own, with only prose forbidding it. Maister's engine refuses a gate answer no person gave, using a hook that records who answered each question. The user wants full control over every stage.

## Decision
- Two hooks record the user's answers into every active run's `answers.jsonl`:
  - `UserPromptSubmit`: the typed message;
  - `PostToolUse` on `AskUserQuestion`: the picked answers. Declined or unanswered questions record nothing.

  Only the harness runs hooks, so the model can't write these records.
- `keram-state approve` and `retry --grant` each consume one answer recorded since the previous approval. With none, or when the latest answer reads as a refusal (no, stop, revise, change, nie…), they exit 2 and the workflow asks the user. The approval stores the answer's text and time, which is the audit trail of who said what.
- `KERAM_APPROVALS=trust`, an environment variable only the user can set, skips the check for headless or CI use.
- A third hook (SessionStart, matcher `compact`) prints where active runs stand after the conversation is compacted: facts only, no rules.
- Confirmation gates offer Confirm / Revise / Stop uniformly. Revise rounds count against a limit of 5 per stage (`revise-<stage>`).

## Consequences
- An approval can no longer happen without a user turn since the last one. It's still possible for an unrelated user message ("ok, go on") to authorise the next approval; the stored answer text makes that visible in review.
- Evals and headless runs that reach an approval need `KERAM_APPROVALS=trust`, or they stop at the gate, as the existing ones already do.
- Small cost: the answers hook runs on every user message (a few milliseconds, no model tokens).
