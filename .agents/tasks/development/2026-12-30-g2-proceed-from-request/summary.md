# Accept a G2 "proceed marked" choice written in the request
A product run whose request pre-chose G2's "proceed with blocking questions marked" no longer stops at G2; it approves that one gate by quoting the request.

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 quote from the request approves G2 | passed | evidence/e2e.txt (real hook, init, approve) |
| AC-2 refusals: other action, wrong/unrelated/negated quote, no request, stale, second use, after reopen | passed | evidence/e2e.txt, e2e-reopen.txt |
| AC-3 plain approve ignores the request | passed | evidence/e2e.txt |
| AC-4 decide.md, SKILL.md, ADR-0019 | passed | read |
| AC-5 product-epic-shape: both plugin runs pass G2 and draft | passed | evidence/eval-g2.json (1.00 / 1.00; before 1.00 / 0.50) |

## Checks
`make check` exit 0; 80 state tests, 9 new ones seen failing first.

## Review
1 blocking (any 12-char quote approved G2, incl. a negated one) fixed; 6 advisory fixed, 1 documented.

## Not verified and risks
- Age is checked at init only; the model could edit request.json, as it could answers.jsonl (ADR-0019).
- Dashboard "(from your request)" label not looked at.
- The eval ran before the stricter quote check; its quote passes the final check (checked with is_pre_choice).
