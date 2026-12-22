# Review: independent eyes on the change, then a bounded repair loop

**Goal:** the change has been reviewed for correctness, requirements, quality, conventions, security, error handling, tests and simplicity; confirmed blocking findings are fixed and re-checked, and advisory ones are reported.

## 1. Choose reviewers by risk
Use capabilities (`P/adapters/capabilities.yaml`), not a reviewer per perspective:

| Capability | When | Covers |
|---|---|---|
| `code-review` | always | correctness, quality, readability, conventions, maintainability, simplicity, scope of each finding |
| `security-review` | the change touches auth, user input, secrets, payments, personal data or external calls; always at complex | security |
| `test-quality-review` | standard and complex | test coverage of the changed behaviour, edge cases, test quality |
| `error-handling-review` | the change adds or alters error handling, retries, IO or concurrency | error handling, silent failures, observability of failures |
| production readiness (inline checklist) | complex | config, migrations and rollback, logging and metrics, performance at expected load |

**A reviewer's answer is input for you, not the end of the run.** `keram:review` and the built-in reviews write a user-facing verdict; take their findings into §3 and carry on through verify and finalize. Never end your turn on a reviewer's output.

Read the project profile (`.agents/config.yml` `project:`), if there is one, and pass it to each reviewer, so checks fit the type of project. Standard: `code-review` plus the one or two others the risk calls for. Run independent reviewers in parallel (one message) when there are several. Give each the diff range (`git diff <base>...` plus uncommitted changes), the acceptance criteria, and the run's `plan.md`.

## 2. Requirements compliance (you, deterministic)
For each acceptance criterion: which code implements it, and which test exercises it (`file:line`). A criterion with no implementation is a blocking finding. One with no test goes to verify to be covered there, or is a finding.

## 3. Consolidate
- **Deduplicate:** the same issue from two reviewers is one finding.
- **Validate each finding against the code** before acting. Reviewers are sometimes wrong: read the cited lines and check the claim. Mark each confirmed, rejected (with the reason), or uncertain.
- **Classify:** severity (**blocking**: wrong behaviour, a broken criterion, security, data loss, a failing or missing check; **advisory**: everything else), confidence (high, medium, low), and impact.
- Log them in `work.md` `## Review log`: `| Round | Finding (file:line) | Source | Severity | Confidence | Outcome |`.

## 4. Repair loop (bounded)
For confirmed blocking findings:
1. `keram-state retry <run> repair`. If it exits 2, stop: show the remaining findings and ask the user (continue with `--grant`, accept a finding, or stop).
2. Fix them. Update or add tests.
3. Re-run the affected checks and record them again (`implement.md` §3). Your edits made earlier evidence stale.
4. Re-review only the affected areas: `keram-state retry <run> review`, then the reviewer that raised the finding, on the new diff.

Advisory findings: fix the cheap, clearly right ones; list the rest in the report with your reason. Never accept a blocking finding on your own: present it to the user with the trade-off.

## 5. Close
When no confirmed blocking finding is open (fixed, or accepted by the user): `keram-state gate <run> review no-blocking-findings passed`. A finding the user accepted: `needs_approval --reason "<finding> accepted by the user"`, then `keram-state approve <run> gate:review.no-blocking-findings`. Then `keram-state advance <run>`.
