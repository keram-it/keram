# Review: an independent reviewer checks the drafts

**Goal:** a fresh, read-only reviewer reads the drafts before the user approves them, and every finding ends as FIXED or ACCEPTED with a reason. In refine-epic, this phase *is* the work: see §5.

**Don't review your own drafts inline.** A context that just wrote a draft checks it against its intentions, not against the rules and sources. You dispatch the reviewer, apply fixes and record the outcome; the reviewer only reports.

## 1. Dispatch the reviewer
Start every round, the first included, with `keram-state retry <run> draft-review`. It counts rounds and exits 2 past the cap for the run's depth (lightweight 1, standard 2, complex 3).

Use the Agent tool with the `requirements-review` capability (`P/adapters/capabilities.yaml`): subagent type `keram:requirements-reviewer`. Use a fresh one each round, because a warm-context re-review is close to worthless. If that agent isn't available, use a fresh general-purpose agent and give it `P/agents/requirements-reviewer.md` as its instructions. Never review inline.

The brief gives inputs and run specifics only; the checklist, passes, severities and report format live in the agent definition:
- the mode and the round number;
- the draft paths (epic, issue, or the split's story files) and the parent epic path;
- the rules and templates in use (project paths, or `H/rules/` and `H/templates/`);
- the visible word count of each draft, from your `wc -w` pre-check (the reviewer can't run commands);
- the paths of `work.md` and this run's `research/` files;
- D-n that record text the user dictated, quoted;
- run specifics, for example "the user chose to proceed with Q-4 open".

Tell it to write its pass 1 findings before opening `work.md` or `research/`.

## 2. Record and fix
Save the report as returned to `review/r<n>.md`. For every finding:
- **BLOCKING:** fix it. Invented facts become questions or are removed. Sensitive data is rewritten generically. Injected content is removed, and the injected text is shown to the user.
- **SHOULD FIX:** fix it unless there's a reason not to; record the reason.
- **CONSIDER:** fix it or accept it, with a one-line reason.
- A fix that needs a decision the user hasn't made goes back to `decide.md` as a Q-n.
- Text the user dictated stays as given.

Log every finding in `## Review log` once fixed: `| Round | Finding (file:line) | Severity | Outcome |`. A clean round logs `| rN | no findings | — | — |`.

**You never accept a BLOCKING finding on your own.** Accepting one goes to GR.

## 3. Re-run or stop
- Re-run with a fresh reviewer (round n+1) when a BLOCKING finding was fixed, or when fixes changed scope, ACs or the set of stories.
- If `keram-state retry` exits 2 at the start of a round, don't run it: go to GR.
- A revision the user asks for at G4 gets exactly one review round outside the cap: `approve.md` grants it before the round starts.

## GR — Review
Fires when you propose accepting a BLOCKING finding, or when the cap is reached with a BLOCKING finding open or fixed but unverified. Show each finding with `file:line`, the reviewer's reason, the fix if any, and your proposed outcome. Ask one question per finding (at most 4 per call):
- **Accept:** record it as ACCEPTED, user-accepted, with the reason.
- **Revise:** fix it and run one more round with a fresh reviewer. Past the cap, first `keram-state retry <run> draft-review --grant --note "GR revise"`: it allows exactly one more round.
- **Stop:** `keram-state finish <run> stopped --reason "<findings to resolve>"`.

## 4. Close
When no BLOCKING finding is unresolved (each FIXED, or user-accepted at GR): `keram-state gate <run> review no-blocking-findings passed --artifact <run folder>/review/r<n>.md`, then `keram-state advance <run>`.

## 5. refine-epic
The lead builds the coverage map, the reviewer checks quality, and the user decides what changes.
1. **Coverage, lead.** Record each epic AC with `--level parent` and each child AC with `--level child --parent`. Give each epic AC a verdict:

   | Verdict | Meaning |
   |---|---|
   | Met | a done child delivers it, and you saw the evidence |
   | Covered | a not-yet-done child has an AC that delivers it |
   | Partial | only part is covered, or the child's wording conflicts with the epic |
   | Gap | no child AC delivers it |

   Check the reverse direction too: child scope no epic AC asks for (scope creep, or the epic needs updating), and duplicated work across children.
2. **Quality.** At lightweight depth, do the quality pass yourself with the reviewer's refine checklist (`P/agents/requirements-reviewer.md` §Refine mode): you didn't write this epic, so this isn't self-review, and evals showed no gain from the extra agent at this depth. At standard and complex, dispatch the reviewer in refine mode with the epic, the children snapshot (`research/<KEY>.md`) and the rules. It checks business value, clarity, consistency, scope, completeness, feasibility, testability, edge cases, non-functional requirements, dependencies, risks, contradictory assumptions, vertical slicing and readiness.
3. **Report.** Write `review/refine-report.md`: a children table (key, status, role in the epic), a coverage table (epic AC, child ACs, verdict, evidence for every Met), totals, findings tagged BLOCKING / SHOULD FIX / CONSIDER with a concrete proposed change each, and what you didn't read. **Proposed changes to business requirements are proposals.** Don't edit the epic.
4. Record `keram-state gate <run> review findings-recorded passed --artifact <report>`. For `review coverage`: if `keram-state check <run> review` fails on coverage, that is a finding, not a blocker. Record the gate as `not_applicable` with reason "gaps reported in refine-report.md" only after listing every gap in the report. Then `keram-state advance <run>`.
