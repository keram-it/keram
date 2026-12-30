# Bring back the old story and epic shape in Keram's defaults
Keram's default product rules now write stories and epics in the shape of the older apollo jira rules, minus the apollo-only parts.

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 story template shape | passed | read + evidence/final-grep.txt |
| AC-2 no code pointers, process or epic work in stories; no epic tags | passed | evidence/final-grep.txt |
| AC-3 budgets and plain writing; Details in task, spike, bug | passed | evidence/final-grep.txt |
| AC-4 draft, split, reviewer check the rules | passed | evidence/final-grep.txt |
| AC-5 worked example, 316 visible words | passed | evidence/AC-5-wordcount-final.txt |
| AC-6 epic: title + 4 sections, rest to Epic context | passed | evidence/final-grep.txt |

## Checks
`make check` (test, lint, validate) exit 0, 2026-12-30. Must not break: split.md still records child ACs with --parent and the coverage matrix; make check covers keram-state's split check.

## Review
Round 1, one independent reviewer: 3 blocking (readiness check blocked older epics, reviewer ignored project rules, epic AC count 3–8 vs 3–7) fixed; 7 advisory, 6 fixed, spike's own Out of scope kept on purpose. Verifier: 26-word sentence and "five sections" wording fixed.

## Decisions and trade-offs
- D-1 apollo-only rules stay out (team codes, E2E criterion, Perses checklist).
- D-2 epic goes back to the short apollo shape.

## Not verified and risks
- No eval run: whether agents actually draft in the new shape is untested. The product-split-vertical and product-refine-coverage evals use older-shape fixtures; readiness now accepts them.
- change-explainer.html not written.

## Suggested pull request
Title: Write stories and epics in the shorter apollo shape

## Follow-up (same day, after the run closed)
- The user asked for apollo's exact format: headings now match apollo's templates (`## Story Title`, `## User Story`/`## Goal`, `## Designs`, `## Open Questions`, `## QA steps`, `## Acceptance Criteria`, `## Details`; epic `## Epic Title`, `## Business Goal`, `## User Problem`, `## Desired Outcome`, `## Epic Description`). Publish drops the title section and renders Details as an expand.
- New eval `product-story-shape`, 2 runs per arm: new rules 1.00 / 1.00; no plugin 0.57 / 0.57; old rules 0.43 / 0.43 (results/product-v0.7-product-story-shape*.json). `make check` exit 0 after the follow-up.
- The run's recorded gates predate these follow-up edits; they were checked by make check and the eval only.
- Epic eval `product-epic-shape`, 2 runs per arm: plugin 1.00 / 0.50, no plugin 0.50 / 0.50. The 0.50 plugin run stopped at G2 before drafting: keram-state's `approve` refuses the prompt's pre-chosen "proceed with blocking questions marked" (bound approvals, commit 24b69f3), which conflicts with product SKILL.md §Question budget. Pre-existing, not caused by this change. The run that drafted had the apollo sections only, no column or endpoint, 446 body words.
- Split regression `product-split-vertical`: plugin 1.00 / 1.00 (coverage matrix for all 6 epic ACs), no plugin 1.00 / 0.62.
