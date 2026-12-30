# 2026-12-30-g2-proceed-from-request

Workflow: develop · depth: standard · state: `state.json` (machine-owned; change it with keram-state)

## Decisions

| D-n | Decision | Rationale | Source |
|---|---|---|---|

## Open questions

| Q-n | Severity | Question | Affected requirement | Status |
|---|---|---|---|---|

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|

## Notes

## Commands
`make test` · `make lint` · `make validate` (all: `make check`). Eval: `claude plugin eval plugins/keram --case product-epic-shape --scaffold ...`.

## Must not break
If any action other than the allow-listed G2 can be approved without a fresh user answer, ADR-0017's control is gone. Check: existing `Approvals` tests plus new tests that --from-request refuses other actions and plain approve ignores the request.

## Root cause
answers.py writes answers only to runs that already exist (plugins/keram/hooks/answers.py:64); the request is submitted before `keram-state init`, so take_answer (scripts/keram-state:784) finds nothing for G2.

## Decisions (user)
- D-1 ACs AC-1..AC-5 confirmed; out of scope: develop's discover gate, other pre-choices.
- D-2 design: hook writes <root>/.last-request.json; init copies it into the run; approve --from-request takes an exact quote, allow-listed actions only.

## Review log (round 1, general-purpose reviewer as code-review fallback)
| Finding | Severity | Outcome |
|---|---|---|
| keram-state quote check: any 12-char substring (or a negated "don't proceed") approved G2 | blocking | fixed: quote must say proceed + mark/blocking, no negation in the 5 words before; tests fail on the old check |
| dashboard can't tell request approvals apart | advisory | fixed: "(from your request)" |
| reopen allowed a second request use | advisory | fixed: superseded approvals count |
| future `at` passed the age check | advisory | fixed |
| abspath vs realpath key | advisory | fixed: realpath |
| tests' hook() could write the real ~/.local/state | advisory | fixed: scratch default |
| store holds latest prompt, privacy note | advisory | documented in ADR-0019 |
| test gaps: broken store, hook silent, reopen | advisory | added; trust + --from-request not added (trust doesn't apply to --from-request by design) |
