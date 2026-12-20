# Approve: the user reads the full drafts and approves them

**Goal:** every item of the run approved by the user, word for word, or the user has stopped.

## 1. Prerequisite
Approval needs a review. If `## Review log` has no round for this run's drafts, or a draft changed in content after the last round's fixes, say so and offer `review.md` first. Never approve an unreviewed draft.

## 2. Show the full drafts
Show each draft in full, exactly as it will reach the tracker, without frontmatter. Never a diff or a summary: the user approves the text, not a description of it.
- **Split:** in delivery order, grouped by increment, each group headed by its demo statement.
- **refine-epic:** show `review/refine-report.md` and each proposed change as before → after text. Approval applies to the changes the user picks.
- **Alongside:** the ACCEPTED findings with their reasons, and the open NON-BLOCKING questions.

## G4 — Approval
- **Approve (Recommended):** every item shown is approved.
- **Revise (with notes):** apply the changes to the sections named, record the notes as D-n (dictated text verbatim as its own D-n), then `keram-state retry <run> draft-review --grant --note "G4 revise"` and run exactly one review round (`review.md`), then show the full drafts again.
- **Step back to decide:** a decision is wrong or missing. Run `decide.md`, then revise the affected drafts.
- **Stop:** `keram-state finish <run> stopped --reason "<what's needed>"`.

After 3 revision rounds, the options become Approve current / One more revision / Step back. Repeated revision signals a decision problem, not a wording problem.

The user may approve the rest and hold one item back. The held item stays `draft`, and publish leaves it out.

## On approval
- Each approved draft gets `status: approved` and today's `updated`.
- refine-epic: apply the approved changes to the local epic and story drafts (create them from the tracker text if needed), as `approved`. Rejected proposals are recorded as D-n and not applied.
- `keram-state approve <run> <action>` (`approve-draft`, or `approve-changes` for refine-epic), with the user's words as `--note`.
- `keram-state gate <run> approve user-approved passed`, then `keram-state advance <run>`.

Approval doesn't publish anything. Publishing happens only at G5.
