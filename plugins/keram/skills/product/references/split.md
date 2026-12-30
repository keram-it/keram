# Split: cut an approved epic into vertical stories

**Goal:** an approved split proposal in `work.md`, and one draft per row, in delivery order, with every epic acceptance criterion covered and nothing out of scope added.

Read in full, every time: the project's split, story and AC rules, or `H/rules/slicing.md`, `H/rules/story.md`, `H/rules/acceptance-criteria.md`, `H/templates/story.md` (plus `task.md` and `spike.md` for those rows), and `H/rules/writing.md`.

## 1. Readiness check first
Check the epic against the readiness list in the epic rules (`H/rules/epic.md` §Ready to split). **If any condition fails, stop.** List the failures and offer create-epic to fix them. Never split around a gap. A G2 choice to proceed with marked items doesn't lift this check.

## 2. Take stock
- List and read the existing stories of the epic, locally and in the tracker (research read them). Record each one's id, title, status and key.
- An existing story that fits the new proposal keeps its file and key. It's refined in place, never duplicated.
- A story the proposal no longer needs isn't deleted. Name it in the notes and ask the user what to do with it.
- **Refining an approved split:** start from `## Split proposal`. Change only what new decisions or epic changes require, and mark the changed rows. If the epic's ACs changed, re-check coverage for every AC.

## 3. Record the epic ACs
For each epic AC: `keram-state ac <run> add AC-n --level parent --text "<short>" --ref <epic key or path>` (skip ACs already recorded).

## 4. Build the proposal
Apply the slicing rules in order:
1. **Increments:** each a demoable outcome with a one-line demo statement. A spike comes first only for an unknown that blocks the slicing.
2. **Stories per increment:** vertical slices, each delivering observable value on its own. No slicing by layer ("API", "DB", "UI"). If team boundaries force a split, each team's story still ends in something a tester can observe.
3. **Enablers and spikes** only when justified, each with the first increment that needs it and, for spikes, a time-box and expected output.
4. **Order and dependencies:** delivery order, `Depends on` and `Ships with` by title or `{{KEY:<slug>}}`.
5. **Sizing:** each story plausibly fits one iteration. A doubt is a NON-BLOCKING question, never an invented estimate.
6. **Coverage matrix:** every epic AC maps to at least one story AC, or to a named cross-story verification scenario. An uncovered AC is a gap. A story AC that no epic AC asks for is out of scope: remove it or ask.

Use only facts from `research/`, the epic, `## Epic context` and `## Decisions`. A story that needs an unknown contract gets a spike, not a guess.

## 5. Show the proposal
Show three tables, then notes.

| Increment | Demo statement | Epic ACs |
|---|---|---|

| # | Title | Type | Increment | Goal | Depends on / ships with | Story ACs → epic ACs |
|---|---|---|---|---|---|---|

| Epic AC | Covered by (story · AC) | Cross-story verification |
|---|---|---|

Notes: existing items kept or refined, items no longer needed, duplicates found, sizing questions, and anything the split couldn't cover.

## G3 — Split proposal
Fires before any story file is written. Ask one question:
- **Approve (Recommended):** write the stories as proposed.
- **Revise:** the user gives notes; revise and show the full proposal again.
- **Step back to decide:** a question changes the split. Run `decide.md` for it, then propose again.

On approval:
- `keram-state approve <run> approve-split` and `keram-state gate <run> split split-approved passed`.
- For each story AC: `keram-state ac <run> add S<n>-AC-<m> --level child --parent AC-<k> --text "<short>"`. For each cross-story scenario: `keram-state ac <run> set AC-<k> --covered-by "cross-story:<name>"`.
- `keram-state check <run> split` must pass. A coverage failure lists the uncovered epic ACs: fix the proposal and ask G3 again. Never write files on a failing check.
- Replace `## Split proposal` in `work.md` with the approved tables, plus a history line per revision.

## 6. Write the story files
One file per new or changed row, in delivery order, from the template for its type, with `epic` and `epic_key` in the frontmatter and `status: draft`. Its `Details` carry the row's `Increment:` line, `Ships with:` and `Depends on:`. Its criteria carry no `(epic AC-n)` tags: the coverage matrix and the run state hold that link. Existing files are refined in place. Then run the pre-check (`draft.md` §4) on each file, and the split checklist in the slicing rules on the set. Fix every failure.

Report the file list in order, then `keram-state advance <run>`.
