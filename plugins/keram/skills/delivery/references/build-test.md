# Build testing phase

**Goal:** the product's behaviour is tested at every level the environment allows, each requirement has evidence, every gap is named, and the user decides what to fix.

## 1. Choose the levels
Read the project profile (`.agents/config.yml` `project:`): its type and platforms decide which levels apply (a mobile app needs emulator or simulator end to end; a library doesn't).

Use what the stack and the environment support (`P/adapters/verification.md`), and say which ran and which couldn't:

| Level | Typical tools | What it proves |
|---|---|---|
| Unit | the stack's runner (`flutter test`, `pytest`, `go test`, `vitest` …) | logic, edge cases, calculations |
| Integration | the same runner against real persistence and in-process services | storage, migrations, sync, mapping |
| Widget / component | `flutter test` widget tests, testing-library | UI states, accessibility labels |
| End-to-end, mobile | Flutter `integration_test` on an Android emulator (`flutter emulators --launch <id>`, `flutter test integration_test -d <device>`), the iOS simulator on macOS (`xcrun simctl`), or Maestro or Patrol if the project uses them | the main user flows on a real runtime |
| End-to-end, web | Playwright (`npx playwright test`) or the browser tool the user's instructions name | flows in a browser |
| API | the project's API tests, or `curl` against a local server | contracts and error handling |
| Exploratory | drive the app by hand through the main flows; screenshots to `evidence/` | what scripts miss: layout, feel, error messages |

Start emulators and long-running processes in the background, wait for them to be ready, and stop them afterwards. Heavy commands go through the user's queueing tool if their instructions name one. **Don't install SDKs, emulators or browsers without asking.** A level that can't run here is `blocked`, with what's missing.

## 2. Run and record
- The full suite: `keram-state gate <run> test test-suite passed --command "<cmd>" --exit-code 0`, or `failed` with the reason.
- End to end: `keram-state gate <run> test end-to-end passed --command "<cmd>" --exit-code 0`, or `blocked` / `not_executed` with the reason (the user decides).
- **Must not break:** the check for the item in `scope.md`, shown failing once first (`H/references/proof.md` §1–2): `keram-state gate <run> test must-not-break passed --command "<cmd>" --exit-code 0`, or `failed` / `blocked` with the reason.
- **Stranger test:** a fresh clone, the README word for word, the main job on the real build (`H/references/proof.md` §4): `keram-state gate <run> test stranger-test passed --command "<the README commands>" --exit-code 0`. Everything the README didn't say is a finding.
- Per requirement: walk every R-n and name the tests and checks that cover it. A requirement with no executed evidence is a finding. Record `keram-state gate <run> test requirements-verified passed`, or `needs_approval` listing the uncovered ones.
- Save screenshots of the main screens and flows to the run folder's `evidence/screens/`. Finalize uses them in the docs.

## 3. Design comparison (a stop)
With a UI: put the end-to-end screenshots beside the confirmed mockups, one row per screen and state, in `evidence/screens/compare.html`, and mark each clear difference. Ask: **The built screens match (Recommended)** / Differences to fix (the user names them; each becomes a T-n finding) / Stop. On the answer: `keram-state approve <run> confirm-built-design`, gate `test design-matches passed`. Without a UI: `not_applicable --reason "no user interface"`.

## 4. Findings and the decision
Every failure, flaky test, design difference the user named, missing coverage of a requirement, blocked level, or problem found while exploring becomes a finding: `keram-state item <run> add T-<n> --text "<severity>: <problem> (<where>)"`. Prioritise blockers (a broken core flow, data loss, a crash), then should-fix, then nice-to-have, each with a recommended fix and its effort.

Show the table and ask, as in review: **Fix blockers + recommended (Recommended)** / Fix blockers only / Choose per finding. Also ask, defaulting to yes: **re-run the review after the fixes?** and **re-run the tests after the fixes?** Record the decisions with `keram-state item … --decision FIX|DEFER|WONT_FIX`, and the two choices as D-n. Auto-fix follows the user's choice from review (`build-review.md` §Auto-fix).
