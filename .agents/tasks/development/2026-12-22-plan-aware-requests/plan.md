# Plan: plan-aware requests
Approach: prose-only. Router routes planned-item requests to develop; discover gets a "planned item" input kind that reads the roadmap/plan and newest run summaries (folders are date-prefixed, so no script change); finalize's Next: names item + source.
Out of scope: build/research workflows resolving items; a keram-state "latest run" command.

## Steps
1. skills/make/SKILL.md §1 — AC-1
2. skills/delivery/references/discover.md §1 — AC-2
3. skills/delivery/references/finalize.md §4 — AC-3
4. evals/develop-plan-next (fixture: roadmap + prior run summary; prompt `/keram:make next`) — AC-1, AC-2
5. make check — AC-4

## Tests and verification
| AC | Test | Functional check |
|---|---|---|
| AC-1 | eval develop-plan-next (Skill keram:develop) | read router text |
| AC-2 | eval (reads roadmap + summary; AC text names the item) | read discover text |
| AC-3 | — | read finalize text |
| AC-4 | make check | lint budget line |

## Risks
- Eval can't run from this session (nested runs get read-only tools) → user runs it from a plain terminal.
