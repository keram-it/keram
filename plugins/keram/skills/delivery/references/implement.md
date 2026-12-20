# Implement: build it in small, checked steps

**Goal:** the change is in the code, tests cover the acceptance criteria, and build, tests and lint have really run on the result.

## 1. Work incrementally
- Follow the plan (or, at lightweight, the one-line approach). One step at a time; keep the code buildable between steps.
- Match the surrounding code: naming, structure, error handling, comment density, test style. Reuse existing helpers.
- The smallest change that meets the criteria. No unrelated clean-ups. If you find something else wrong, note it for the report.

## 2. Test-first where it pays
- **Bug:** write the test that reproduces it first, and **run it to see it fail** for the right reason. Record that run: `keram-state ac <run> set <regression AC> --status failed --reason "red: reproduces the bug before the fix" --command "<cmd>" --exit-code <n>`. Then fix, and run it again to see it pass.
- **Feature:** write or extend tests for each acceptance criterion alongside the code, unit and integration as the project does them. Test behaviour, not implementation details.
- **Refactor:** the pinning tests pass before you start and after every step.
- No test harness in the project: say so, and plan how behaviour will be verified instead (verify stage). Don't add a framework unless the user agrees.

## 3. Run the checks
Use the commands found in discover. Run each one, read its output and exit code, and record it straight away:

```
keram-state gate <run> implement build passed --command "<cmd>" --exit-code 0
keram-state gate <run> implement tests passed --command "<cmd>" --exit-code 0
keram-state gate <run> implement lint  passed --command "<cmd>" --exit-code 0
```

- **Failure:** fix the cause and re-run. Use the `debugging` capability for failures that aren't obvious. Never weaken a check to make it pass.
- **No such check in the project** (for example no linter): `not_applicable --reason "<what you looked for>"`.
- **Can't run here** (missing toolchain, network, credentials): `not_executed` or `blocked`, with the reason. The user will be asked to accept it.
- Type checks and static analysis the project uses count as lint or build; name them in the command.
- Tests: run at least the tests for the touched area now; the full suite runs in verify.

## 4. Close
`keram-state advance <run>` must pass. If it reports stale evidence, you edited code after a check: re-run that check.
