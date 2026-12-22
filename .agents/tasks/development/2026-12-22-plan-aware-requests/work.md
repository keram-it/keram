# 2026-12-22-plan-aware-requests

Workflow: develop · depth: standard · state: `state.json` (machine-owned; change it with keram-state)

## Decisions

| D-n | Decision | Rationale | Source |
|---|---|---|---|
| D-1 | Resolve planned items in prose (discover), no keram-state command | Run folders are date-prefixed; globbing summaries is enough | agent, 2026-12-22 |

## Open questions

| Q-n | Severity | Question | Affected requirement | Status |
|---|---|---|---|---|

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|
| 1 | discover.md: no path when no roadmap/summary | blocking | fixed: say so, ask for scope |
| 1 | discover.md: "next" stale (roadmap never ticked); roadmap vs summary precedence | blocking | fixed: finalize ticks delivered item; summaries count as delivered; mismatch is a gate |
| 1 | evals/develop-plan-next no-out-of-scope fails a good "no PDF export" AC | blocking | fixed: grader dropped |
| 1 | build plan.md path missing; newest summary from any workflow | advisory | fixed: tasks/*/*/plan.md; develop+build summaries only |
| 1 | build/research Next: lacks source | advisory | fixed |
| 1 | "next" isn't a handle, so resume never runs | advisory | fixed: item name becomes the slug for find |
| 1 | no-restate-question too narrow; [^\n] spans JSON; max_turns 30 | advisory | fixed |
| 1 | no depth grader | advisory | fixed: routes-standard |
| 1 | reads-roadmap misses Explore-subagent reads | advisory | not fixed: edge case; tool calls inside subagents rarely carry the path to the trace |

## Notes
