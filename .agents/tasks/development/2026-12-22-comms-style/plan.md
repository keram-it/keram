# Plan: precise replies, gated questions, a next step
Approach: tighten the always-on `## Communicate` rules in `core/AGENTS.md` (every session gets them), then make each workflow's final message follow them: questions as an AskUserQuestion gate, and a closing next-step proposal as a ready `/keram:make` command taken from the plan or roadmap.
Out of scope: tracker-text rules (`product/rules/writing.md`), router output.

## Steps
1. `plugins/keram/core/AGENTS.md` §Communicate — covers AC-1, AC-2, AC-3
2. `skills/delivery/references/finalize.md` §4, `build.md` §12, `research.md` §5, `init/references/setup.md` Next — covers AC-4
3. New eval `evals/comms-final-gate` (commit, then push gate and next step) — covers AC-2, AC-3
4. `make test lint validate` — AC-5

## Tests and verification
| AC | Test | Functional check |
|---|---|---|
| AC-1..3 | eval `comms-final-gate` (run only with the user's go-ahead: uses quota) | read the rendered constitution via `hooks/constitution.sh` |
| AC-4 | lint path checks | grep each reference for the gate and next-step wording |
| AC-5 | `make test`, `make lint`, `make validate` | lint budget line |

## Risks
- Constitution budget → keep the addition under ~150 tokens.
- AskUserQuestion may not work in headless evals → grader also accepts a standalone Yes/No line.
