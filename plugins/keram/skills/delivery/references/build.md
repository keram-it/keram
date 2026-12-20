# Build: from an idea to working, verified software

**Goal:** the product the user described exists, runs, and is verified slice by slice against agreed requirements, with every decision and check on record.

**Out of scope:** Jira and pull requests. Build never creates epics, stories or issues, never opens or reviews PRs, and never posts anywhere. Those are manual commands the user runs themselves. The plan lives in the run folder.

**When the request asks for more than build does:**
- **Jira or PR skills named in the request** (create-epic, split-epic, refine-epic, create-issue, review-pr, address-pr-feedback): don't run them. The slice plan in step 2 holds the vertically sliced stories with acceptance criteria locally. In the final message, name the manual commands the user can run to put them into Jira.
- **Skills, agents or tools the request names that aren't available** (for example a reverse-engineering skill): say so once, early, and say what you'll use instead (the `research` capability, official docs). Never act as if an unavailable tool ran.
- **Document locations and phases the request specifies** (for example `docs/research/<topic>/`, `docs/adr/`, a phase roadmap): honour them. Write those documents where asked, as well as the run folder's summary, and plan slices within the user's phases unless research shows a dependency that forces another order (then say why).
- **Very large requests:** the MVP in step 1 is the first slice set; the rest of the user's roadmap becomes later slice sets, planned when the MVP is done.

`keram-state` means `python3 "P/scripts/keram-state"`. Start: `keram-state init --workflow build --slug <product> --depth complex` (or resume with `--run`).

## 1. Analyse, then the decisions gate
Follow `P/skills/research/references/research.md` and `P/skills/research/references/kickoff.md` inside this run: frame, gather cited sources, then analyse users, market, requirements, stack options, architecture sketch, risks and MVP. Write `summary.md` as kickoff describes. Choices the request already makes (a stack, a platform, "no backend") are researched too: what supports them and what speaks against them.

Then present the **decisions gate** and wait. Nothing is planned, scaffolded or built before the user has decided. Show a table per group, each row with your recommendation, the main alternative and the reason:
1. **Given in the request:** every choice the user already stated (stack, platforms, storage, backend or no backend, languages…), with what research found for or against it. The user confirms or changes each. Never treat a stated choice as final without showing it, and never reopen one without evidence.
2. **Product and business:** target users, MVP scope and explicit non-goals, monetisation and licensing (including licences of data or assets the product would use), privacy and data posture, and which integrations or external dependencies come first.
3. **Technical:** the stack details still open (frameworks, state management, persistence, packaging, test tooling) and the architecture.

Ask in as few calls as the question budget allows (at most 4 questions per call), recommendations first. Decisions the user leaves to you are recorded as D-n with source "user, delegated"; a standing instruction to use your recommendations covers only small choices, never this gate. Record every decision as D-n, then `keram-state approve <run> adopt-analysis` and `keram-state gate <run> analyse analysis-adopted passed`. Advance.

## 2. Plan the slices (gate: you approve the plan)
- **MVP requirements:** number them R-1, R-2… from the adopted MVP scope. Record each: `keram-state ac <run> add R-n --level parent --text "<short>"`.
- **Vertical slices,** per `P/skills/product/rules/slicing.md` (vertical, INVEST, increments, coverage). The first slice is the thinnest end-to-end path a user can try. Each slice has 3–6 acceptance criteria that trace to R-n: record them with `keram-state ac <run> add S<k>-AC-<m> --level child --parent R-n`.
- **Scaffold first:** the plan starts with the project skeleton, then the slices in delivery order.
- Write `plan.md`: architecture (Mermaid), the slice table (slice · goal · ACs → R-n · depends on), the verification approach per slice, and the risks.
- `keram-state check <run> plan` must show full coverage before you ask. Then ask: Approve the plan (Recommended) / Revise / Stop. On approval: `keram-state approve <run> approve-slices` and `keram-state gate <run> plan slices-approved passed`. Advance.

## 3. Scaffold
Create the project skeleton for the adopted stack, using the stack's own generator where one exists: dependency manifest, source layout, a test runner, a linter or formatter, a `README` with how to build, run and test, and `.gitignore`. Add a minimal CI file only if the user wants one.
- Run build, tests (a trivial passing test is fine) and lint, and record each: `keram-state gate <run> scaffold <build|tests|lint> passed --command "<cmd>" --exit-code 0`. A tool that can't be installed here is `blocked` with the reason, and the user decides.
- Run the `onboard` skill once, so the project docs (`AGENTS.md` or `.agents/docs`) record the commands and conventions every slice will follow.

Advance.

## 4. Build the slices
For each slice, in order:
1. Invoke the `develop` skill (Skill tool, `keram:develop`) with args: `--slice-of <build-run> --slice S<k> --depth standard`, plus the slice's goal and acceptance criteria from `plan.md`. Develop runs its own stages (discover, plan, implement, review, verify, finalize) in its own run, with its own evidence.
2. Link it: `keram-state child <build-run> add <develop-run> --label S<k>`.
3. When develop returns, read its result: done, done with accepted gaps, or stopped.

**Rhythm:**
- After the first slice, check in: what works, how to try it, and anything the plan should change. Then continue unless the user objects.
- After that, continue slice after slice. Stop and ask only for a blocking question, a gate that needs the user, or a slice that stops.
- A requirement change mid-build updates `plan.md` and the R-n/AC records, and the user approves the revised plan.

When every slice is done (or stopped and accepted by the user with `keram-state approve <build-run> child:<run>`): `keram-state advance <run>`.

## 5. Verify the whole
- Run the full test suite, build and lint on the final code, and record `keram-state gate <run> verify regression passed --command … --exit-code 0`.
- Walk every R-n: which slice ACs and evidence cover it. Run the end-to-end user path from slice 1 once more on the final code. Record `keram-state gate <run> verify requirements-verified passed` (or `needs_approval` listing the gaps, then the user decides). Advance.

## 6. Finalize
Write the build's `summary.md` (append to the analysis summary under `## Build result`):
- what was built;
- how to run it;
- each R-n with its status and evidence (from the slice runs);
- decisions D-n;
- known limitations and risks;
- what to build next.

`keram-state gate <run> finalize summary-written passed --artifact <run folder>/summary.md`, then `keram-state finish <run> done`.

Final message: the outcome, how to try it, the requirements table, and what wasn't verified. Offer to commit. Nothing is committed, pushed or published without the user's go-ahead.
