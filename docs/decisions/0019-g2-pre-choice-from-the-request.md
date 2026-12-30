# ADR-0019: A G2 pre-choice in the request counts once

- Status: accepted
- Date: 2026-12-30
- Amends: ADR-0017

## Context
The product rules let the user pre-choose G2's "proceed with the affected items marked" in the request. ADR-0017's hooks record answers only into runs that already exist, and the request comes before `keram-state init`. So `approve` found no answer and stopped the run at G2: one of two `product-epic-shape` eval runs, and any real run that pre-chose it.

## Decision
- The answers hook keeps the latest typed prompt per project in the user's state folder: `${XDG_STATE_HOME:-~/.local/state}/keram/last-request/<hash of the root>.json`, up to 20,000 characters. It stays outside the repository, so projects without Keram get no files.
- `keram-state init` copies it into the run as `request.json` when it is at most 60 minutes old.
- `keram-state approve <run> <action> --from-request "<quote>"` records an approval with source `request` only when:
  - the action is allow-listed (`FROM_REQUEST`: `gate:decide.blocking-questions-resolved`);
  - the quote is at least 12 characters, appears in the request word for word (ignoring case and whitespace), says "proceed" followed by "mark" or "blocking", and no negation (not, don't, never, no, nie) comes within the 5 words before it;
  - the request hasn't already approved that action in this run, reopened stages included.
  Otherwise it exits 2 and the workflow asks the gate.
- A plain `approve` never counts the request as an answer.

## Consequences
- A pre-chosen G2 no longer stops a run; every other approval still needs a fresh answer.
- The approval stores the quoted words, so the audit shows what the user wrote.
- Like `answers.jsonl`, `request.json` is protected only by being written by the harness's hooks; the shell guard doesn't block the model from writing either file.
- The hook keeps the latest prompt of every project in plain text in the user's state folder, Keram project or not. It's the user's own text on their own machine, overwritten by the next prompt.
- The store holds the latest prompt, not necessarily the request: an answer typed before `init` replaces it, and G2 is then asked. That fails safe.
- The dashboard marks request approvals "(from your request)".
- A prompt from another session of the same project within 60 minutes can be copied into a new run. It can only approve G2, and only if it holds the quoted choice.
