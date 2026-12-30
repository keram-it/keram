# Plan: accept a G2 pre-choice from the request
Approach: the answers hook also overwrites `<root>/.last-request.json` with each typed prompt. `keram-state init` copies it to the run's `request.json` when it is at most 60 minutes old. `approve <run> <action> --from-request "<quote>"` checks: action in FROM_REQUEST (`gate:decide.blocking-questions-resolved`), a request.json exists, the quote (at least 12 characters, whitespace and case normalised) is in it, and no earlier approval of that action came from the request. It stores the quote with source "request". Plain approve is untouched.
Out of scope: develop's discover gate, other pre-choices.

## Steps
1. tests/state/test_state.py: new `RequestPreChoice` tests (fail first) — covers AC-1, AC-2, AC-3
2. hooks/answers.py: write `.last-request.json` on UserPromptSubmit — AC-1
3. scripts/keram-state: init copies it; approve `--from-request` — AC-1, AC-2, AC-3
4. skills/product/references/decide.md G2, skills/product/SKILL.md §Question budget, docs/decisions/0019 — AC-4
5. run product-epic-shape eval — AC-5

## Tests and verification
| AC | Test | Functional check |
|---|---|---|
| AC-1 | test_pre_choice_in_request_approves_g2 | eval |
| AC-2 | test_other_action_refused, test_quote_not_in_request_refused, test_no_request_refused, test_stale_request_not_copied, test_second_use_refused | |
| AC-3 | test_request_is_not_a_plain_answer | |
| AC-4 | read | grep |
| AC-5 | — | eval, 2 runs with plugin |
| Must not break | existing Approvals tests | make test |

## Risks
- `.last-request.json` gets committed with `.agents/` → it's a dotfile at the root; add it to the root's ignore note? It holds only the user's own prompt; init's copy in the run is the audit trail. Mention in ADR.
- Prompt from another session within 60 min copied into an unrelated run → harmless: it only authorises G2 when it contains the quoted pre-choice.
