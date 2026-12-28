# Verify: does it actually work?

**Goal:** each acceptance criterion has been checked against the running behaviour, with recorded evidence, or is honestly reported as not verified, and the full relevant suite passes on the final code.

Passing unit tests and present code are not enough. Exercise the behaviour the criterion describes.

## 1. Choose how to check each criterion
Pick the closest thing to real use that this environment can run (`P/adapters/verification.md`):
- **a library or CLI:** call it as a user would: run the command or script with real inputs;
- **a service or API:** start it (the `verification` capability, `run`), send the requests, check responses and side effects;
- **a UI:** drive it in a browser, per the adapter, and capture screenshots of the states that matter;
- **mobile or device:** an emulator or simulator if available;
- **integration or end-to-end tests** the project already has, when they exercise the criterion;
- **a targeted automated test**, when nothing above can run here. Say that this is test-level evidence.

## 2. Run the checks
- **lightweight:** do it yourself.
- **standard and complex:** use the `functional-verification` capability, the `verifier` agent, in a fresh context. Give it:
  - the run id and the command prefix `python3 "P/scripts/keram-state"`;
  - the acceptance criteria with ids;
  - the commands from `work.md` `## Commands`;
  - what changed (the diff range) and how to start the app;
  - the run folder's `evidence/` path for screenshots and logs.

  It exercises each criterion and records the results in the run state itself. Read its report, and spot-check one claim that matters before relying on it.

Each criterion ends with exactly one status, recorded with evidence:
- `keram-state ac <run> set AC-n --status passed --command "<cmd>" --exit-code 0`, or `--artifact <run folder>/evidence/<file>`;
- `failed --reason …`: go back to implement, then re-run review for the fix;
- `blocked` or `not_executed --reason "<what's missing: emulator, credentials, network, browser>"`.

**Never record `passed` for a check that didn't run.**

## 3. Must not break (standard and complex)
Run the check for the item in `work.md` `## Must not break` hard, once, on the final code, after you've seen it fail once (`H/references/proof.md` §1–2). Then `keram-state gate <run> verify must-not-break passed --command "<cmd>" --exit-code 0`, or `failed` / `blocked` with the reason. A UI change also compares the built screens with the confirmed mockup; clear differences are findings.

## 4. Regression
On the final code, before checking gaps: run the full relevant test suite (and the build if it's separate), then `keram-state gate <run> verify regression passed --command "<cmd>" --exit-code 0`. If it fails outside your change, show the failures and ask before touching unrelated code.

## 5. Gaps
Now run `keram-state check <run> verify`. If any criterion is `blocked` or `not_executed`, it exits 2 and names them (exit 1 means something failed or is missing: fix that first). Show the user each gap, why it couldn't run, what manual check would cover it, and the risk. Then ask: Accept the gaps (manual QA will cover them) / Provide what's missing / Stop. On acceptance: `keram-state approve <run> ac-gaps`.

## 6. Close
`keram-state gate <run> verify acceptance-criteria passed`, then `keram-state advance <run>`.
