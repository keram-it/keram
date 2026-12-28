# Evidence and status

## Statuses
Every gate and acceptance criterion uses exactly one of these:

| Status | Meaning | Required |
|---|---|---|
| `passed` | The check ran and succeeded | the command and its exit code, or an artifact path |
| `failed` | The check ran and failed | the reason |
| `not_applicable` | The check doesn't apply to this change | the reason |
| `not_executed` | It applies, but it wasn't run | the reason; the user must accept it |
| `blocked` | It can't run right now | the blocker; the user must accept it |
| `needs_approval` | Waiting for the user's decision | what's being decided |

## Rules
- **A check counts only after it has failed once.** Before relying on a test or check as evidence, see it go red: on the old code for a bug, or with the behaviour broken on purpose and the break undone afterwards. Keep the red output in `evidence/` (procedure: `P/skills/delivery/references/proof.md` §1).
- **Never record `passed` for something that didn't run.** A test file that exists, a build that "should work" and a stub's output aren't evidence.
- **Record evidence right after running the check,** with `keram-state gate … --command "<cmd>" --exit-code <n>` or `keram-state ac … --artifact <path>`. Evidence is tied to the current code: any later edit makes it stale, and `check` fails until it's re-run.
- **Save evidence files** (logs, screenshots, reports) under the run folder's `evidence/`. Files written elsewhere in the repo change the working tree and make the run's other evidence stale.
- **Name the environment** when a check can't run: no emulator, no network, no credentials, no browser. That's `blocked` or `not_executed`, never `passed`.
- **Map evidence to acceptance criteria.** Each criterion gets its own result; "all tests pass" doesn't cover a criterion no test exercises.
- **Trust exit codes over messages.** Read the actual output; tools can print success and still exit non-zero, or the reverse.
- **The script decides whether a stage closes.** Run `keram-state check` (or `advance`) and report its result. Don't restate it more favourably.

## In the final report
For each acceptance criterion: id, status, evidence (command or artifact), and a short note on anything not verified. Then list what wasn't verified and the remaining risks.
