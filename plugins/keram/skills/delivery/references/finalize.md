# Finalize: a report someone can act on

**Goal:** the user, a reviewer and a tester can each act on the result without re-reading the session.

## 1. Check first
`keram-state check <run> --all` must pass before you call anything done. If it doesn't, fix what it names or report it as unfinished.

## 2. Write the summary
Write `summary.md` in the run folder (standard and complex), or put the same sections in your final message (lightweight, shorter):

```markdown
# <title>
<1–2 sentences: what changed and for whom.>

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 | passed | `<command>` exit 0 · evidence/<file> |

## Checks
build · tests · lint · regression: the command, the result, and the date for each.

## Review
Findings and how each was resolved (fixed / accepted by the user / advisory, not fixed: reason).

## Decisions and trade-offs
D-n from work.md that a reviewer should know.

## Not verified and risks
What wasn't checked and why; what could still go wrong.

## Suggested pull request
Title: <conventional, ≤ 72 chars>
<what and why; how it was verified; anything reviewers should look at first. No filler.>

## QA handoff
Setup, steps and the expected result per criterion, especially those not verified here.
```

Statuses come from the run state (`keram-state show <run>`), never from memory.

## 3. Close
- `keram-state gate <run> finalize summary-written passed --artifact <run folder>/summary.md` (lightweight: `--reason "summary in final message"` and status `not_applicable` instead).
- `keram-state finish <run> done`. It re-checks every stage; if it refuses, say why.

## 4. A slice of a build
When `--slice-of <build-run>` was given, finish the run as above, then return a short result to the build: done or not, the AC table and what wasn't verified. Skip the commit and PR offers; the build continues.

## 5. Final message
Lead with the outcome: done, done with accepted gaps, or not done, and why. Then the AC table, what wasn't verified, the suggested pull request title and description, and the path to `summary.md`. Offer the next steps: commit, push, open the pull request, update the issue. **Do none of them without the user's go-ahead for that action.**
