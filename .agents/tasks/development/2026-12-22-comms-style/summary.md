# Precise replies, gated questions, a next step
Every Keram session now gets these rules: short and precise replies; yes/no and choice questions asked as an AskUserQuestion gate, not tacked onto a paragraph; finished work ends with the next planned item as a ready command.

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 short, precise replies | passed | `hooks/constitution.sh` output · evidence/constitution.txt |
| AC-2 questions as a gate | not_executed (accepted) | rule in constitution; eval can't run from a Claude Code session |
| AC-3 next step as a command | not_executed (accepted) | same |
| AC-4 workflow final steps follow it | passed | finalize.md §4, build.md §12, research.md §5, setup.md §5 |
| AC-5 checks, budget, eval case | passed | `make check` exit 0; always-on ~1707/2000 tokens; evals/comms-final-gate |

## Checks
`make test` · `make lint` · `make validate` (`make check`): exit 0, 2026-12-22.

## Review
8 findings, all fixed (work.md Review log). Blocking: push-gate regex matched the constitution's own example in the hook trace; fixture had no remote.

## Decisions and trade-offs
- D-1: "comms skill" = `core/AGENTS.md` §Communicate plus the workflows' final-message steps (no skill named comms exists).
- D-2: gate = AskUserQuestion; a standalone question line only without the tool.

## Not verified and risks
- Agent behaviour for AC-2/AC-3. `claude plugin eval` launched from inside Claude Code gives the run only read-only tools (`Task, Glob, Grep, Read, Skill, ToolSearch`), so no arm could commit; 4 attempts, ~$2.20. Run from a plain terminal: `claude plugin eval plugins/keram --scaffold --case comms-final-gate --runs 3`.
- The eval grades the gate as a text line, since AskUserQuestion isn't available headless.

## Suggested pull request
Title: Ask with gates and end with a next step in agent replies
Tightens §Communicate in the always-on constitution: precise bullets, no recap; yes/no questions via AskUserQuestion; finish with the next planned item as `/keram:make …`. develop finalize, build retro, research and init follow it. Adds eval `comms-final-gate`. Verified: `make check`; eval not yet run (see summary).

## QA handoff
In any repo with a ROADMAP.md, ask for a small change and a commit. Expect: commit hash in a short reply, a Yes/No gate for the push, a final `Next: /keram:make <next roadmap item>`.
