# Proof: show it works, don't say it

Practices adapted from 100x Engineer Skill (MIT, see `THIRD_PARTY_NOTICES.md`). They sharpen evidence in develop and build. Keram's gates stay in charge: where 100x decides alone and logs it, Keram asks the user at a gate.

## 1. A check counts only after it has failed
A check that can't fail proves nothing. Before you record it as evidence, show it going red once:
- **bug:** the reproducing test fails on the old code, for this bug and not a typo in the command;
- **feature or slice:** break the behaviour on purpose (flip a condition, return early), run the check, see it fail, then undo the break;
- **invariant or calculation:** plant a wrong value, see the check catch it, then undo it.

Save the red output in the run folder's `evidence/` (for example `evidence/<check>.red.txt`) and name it in the gate's reason or in `work.md`. Then record the green run as usual. The planted break must be undone before the green run, and the green run is on the final code.

## 2. The one thing that must not break
Name it early: "If X is wrong, the user stops using it." Develop names it in discover (standard and complex), build in the scope stage. Pick how to check it:

| Kind | When | Check |
|---|---|---|
| numbers | money, prices, scores, units, dates | tests on pure functions: invariants that always hold, plus cases with a known right answer |
| data | anything users create or import | create, reload, restart, edit, delete, export: nothing lost or doubled |
| access | accounts, roles, sharing | two users: one can't read or change the other's data, by URL and by request, not by looking at the screen |
| flow | the main job | the job end to end on the real build, with real input |
| screens | UI, games, dashboards | screenshots at phone and desktop sizes, plus larger text, for each important state |

Run it hard once, on the final code, after it has failed once (§1). Record it as the `must-not-break` gate with its command and exit code, or `blocked` with what's missing.

## 3. Invariants for risky logic
Logic that moves money, signs people in, decides who may see or do what, or can lose data gets stated rules before it's built: its preconditions, what must hold after each operation, and what must always hold (for example "the shares add up to the bill plus the tip, to the cent", "no share is negative"). Write them in `plan.md` next to the slice, test each one, and show each test failing on a planted bug (§1).

## 4. The stranger test (build)
Copy the project as git has it into an empty folder outside the repo (for example `git clone <repo> "$TMPDIR/stranger-<slug>"`), follow the README word for word, and do the main job on the real build, not the dev server. Anything you had to know that the README didn't say is a finding. Record `test stranger-test` with the commands you ran, or `blocked` with the reason. Remove the copy afterwards.

## 5. The fresh judge (build ship stage)
The model that built the product shares its own blind spots. A judge with fresh context runs the product and is asked one question: **"Is this ready to ship? Be brutal."**
- Dispatch a fresh agent each round (subagent type `keram:codebase-reviewer` with lens **J. Ship test**; fallback: a general-purpose agent given `P/agents/codebase-reviewer.md`). Give it only the product summary, the scope list, how to run it, the must-not-break check and, from round 2, the earlier findings with your answers. Keep your opinions out of the brief.
- The judge uses the product as a stranger would (it runs it, clicks through, calls it) and ends with a verdict: **SHIP** or **NOT YET**, with findings by severity.
- Each finding becomes `J-<n>` and goes through the decision table (`H/references/build-review.md`). Never mark a finding rejected without your own evidence (a command output, a screenshot path). If you'd reject more than half, read them again: the usual mistake is defending your own work.
- Fix the FIX findings, then a **new** judge looks again and checks the fixes. Start each round with `keram-state retry <run> judge`; past the limit, ask the user whether to continue (`--grant`) or stop.
- A weak first impression, dead ends, empty screens with no next step and generic looks are findings as much as bugs.

## 6. The receipt
Every final report says what wasn't checked, in plain words: the paths, devices, inputs or states nobody tried. "Not verified" is never empty unless you can say why.
