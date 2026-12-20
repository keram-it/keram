# Verification adapter

How to exercise behaviour in whatever environment the session has. Pick the most realistic option that actually works here, and say which one you used.

## Find what the project offers
- Commands in `<root>/docs/INDEX.md`, `CLAUDE.md`, `AGENTS.md`, `README`, build files (`package.json` scripts, `Makefile`, Gradle tasks, `pyproject.toml`) and CI config.
- Existing end-to-end or integration suites (Playwright, Cypress, Espresso, XCUITest, Maestro, API test collections) and how CI runs them.
- How to start the app locally, and what it needs: ports, env vars, seed data. Never read secret files to find out; ask if it's unclear.

## By kind of software
| Kind | First choice | Fallback |
|---|---|---|
| CLI or library | run the command or a short script against the real code | targeted test |
| HTTP service | start it, `curl` or the project's API client, check responses and stored effects | integration test |
| Web UI | the browser tool this session provides (see below) with screenshots to `evidence/` | the project's Playwright or Cypress suite, then component tests |
| Mobile | emulator or simulator with the project's UI test tool | unit or widget tests; report device behaviour as not verified |
| Batch or job | run it on a small input, check the output | test |

## Browsers
Use the browser the user's own instructions name (for example a CLAUDE.md that says which browser panel or tool to use). Otherwise use whichever browser tool the session provides. Otherwise use the project's Playwright or Cypress setup, if it has one. With none of these, browser checks are `blocked`: say so. Don't install browsers or tools without asking.

## Don't change the project while checking
Exercising real behaviour can write files: data files, caches, databases, generated output. Before you run anything that writes, copy what it needs to a temporary directory and run it there (or point it at temporary data with the project's own options), and restore anything you couldn't avoid touching. A tracked file changed by a check makes the run's other evidence stale and leaves the user with unexpected changes.

## Starting things
- Use the `verification` capability's `run` provider to launch the app when it knows how; otherwise the project's documented command.
- Run long-lived processes in the background, wait for their ready signal, and stop them when done.
- Heavy commands (full suites, builds, end-to-end) go through the user's queueing tool if their instructions name one.

## Evidence
Logs, responses and screenshots go to the run folder's `evidence/`. Record them with `keram-state ac … --artifact`. Files elsewhere in the repo make other evidence stale.
