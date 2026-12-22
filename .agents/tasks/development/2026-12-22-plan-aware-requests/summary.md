# Plan-aware requests
`/keram:make next` or `/keram:make Phase 1 slice 2` is enough: develop reads the scope from the roadmap and earlier run summaries instead of asking you to restate it.

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 router sends planned items to develop | not_executed (accepted) | make/SKILL.md; eval develop-plan-next not run |
| AC-2 discover resolves the item from the plan | not_executed (accepted) | discover.md §1; same eval |
| AC-3 Next: names item + source; ticks delivered item | passed | finalize.md §4 |
| AC-4 checks, budget, eval case | passed | `make check` exit 0 · evidence/AC-4-make-check.txt; router 400/400 words |

## Checks
`make check` (test, lint, validate): exit 0, 2026-12-22.

## Review
3 blocking (no-roadmap fallback; stale "next"; grader failing a good "no PDF export" AC) and 6 advisory findings fixed; 1 advisory not fixed (roadmap reads inside Explore subagents). See work.md.

## Decisions and trade-offs
- D-1: resolve planned items in discover's prose; no new keram-state command (run folders are date-prefixed).
- Router trimmed to its 400-word budget; dropped a line duplicating the table's develop row.

## Not verified and risks
- Agent behaviour (AC-1, AC-2): run `claude plugin eval plugins/keram --scaffold --case develop-plan-next --runs 3` from a plain terminal.
- Projects without a roadmap: discover now says so and asks for the scope.

## Suggested pull request
Title: Resolve "next" and named roadmap items from the plan
Router routes planned items to develop; discover reads roadmap, plans and the newest develop/build summaries; finalize names the next item with its source and ticks delivered ones. Eval develop-plan-next added (not yet run).

## QA handoff
In a repo with docs/product/roadmap.md and a previous run summary, run `/keram:make next`. Expect a develop run whose ACs come from the first open roadmap item, shown for confirmation, without being asked what "next" means.
