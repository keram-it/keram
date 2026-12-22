# 2026-12-22-comms-style

Workflow: develop · depth: standard · state: `state.json` (machine-owned; change it with keram-state)

## Decisions

| D-n | Decision | Rationale | Source |
|---|---|---|---|
| D-1 | "comms skill" = `core/AGENTS.md` §Communicate plus the workflows' final-message steps | No skill named comms exists; that section is the always-on communication guidance (`hooks/constitution.sh`) | agent, 2026-12-22 |
| D-2 | Gate = AskUserQuestion; plain `Yes / No` line only where the tool isn't available | User asked for a gate with yes/no options | user, 2026-12-22 |

## Open questions

| Q-n | Severity | Question | Affected requirement | Status |
|---|---|---|---|---|

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|
| 1 | push-gate regex matched the constitution's example in the SessionStart hook trace (evals/comms-final-gate/graders/push-gate.md) | blocking | fixed: match only the AskUserQuestion tool call |
| 1 | fixture had no remote, so a good run might not offer a push (scaffold.sh) | blocking | fixed: bare origin added |
| 1 | no-trailing-question nearly vacuous | advisory | fixed: match: not_contains on sentence-ending question |
| 1 | gate rule didn't fit open questions (core/AGENTS.md) | advisory | fixed |
| 1 | next-step rule invited made-up roadmap items | advisory | fixed: "if a plan, roadmap or backlog exists" |
| 1 | "not paragraphs" could leak into tracker text | advisory | fixed: scoped to replies |
| 1 | constitution wording verbose | advisory | fixed: merged lines |
| 1 | finalize asked to push a hash before commit | advisory | fixed: "once committed" |

## Notes

## Commands
- test: `make test`
- lint: `make lint` (always-on budget 2000 tokens; was ~1589)
- validate: `make validate` (`claude plugin validate --strict`)
