# 2026-12-30-story-format-quality

Workflow: develop · depth: standard · state: `state.json` (machine-owned; change it with keram-state)

## Decisions

| D-n | Decision | Rationale | Source |
|---|---|---|---|

## Open questions

| Q-n | Severity | Question | Affected requirement | Status |
|---|---|---|---|---|

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|

## Commands
- `make test` (guard, state, help tests), `make lint` (tools/lint-plugin.py), `make validate` (claude plugin validate --strict). `make check` runs all three.

## Diagnosis: old (apollo jira/rules) vs new (Keram defaults)
The old story came from apollo_project_manager/jira (story-rules.md 3,945 words, plain-language.md, a 629-word template). Keram's defaults are a 121-word story template and a 151-word writing rule, so most of that guidance was lost.

| Old (better) | New (Keram default) | Keram cause |
|---|---|---|
| `Goal` for work no user sees; role line only for user-facing stories | "As an SDK developer..." forced on a repo move where "nothing changes for users" | templates/story.md has only the role line |
| Summary: what goes wrong today, what this component must do, result | Summary says what moves, not why it hurts today | template says "what changes and what the user sees" |
| QA steps before ACs, `Before you start:`, short "Do X. Check Y." steps, names what has no hand check | `How to verify` after ACs, long steps tagged (AC-n) | template order and step format |
| ACs plain numbered, short; epic trace lives in the split matrix | `AC-1 (epic AC-2):` prefixes on every line | acceptance-criteria.md and slicing.md require the prefix in the text |
| `Details` last, labelled: Increment, Includes, Out of scope, Ships with, Depends on, Constraints, Interface used by QA | Unlabelled "technical notes" dump: file paths, script and workflow names, an 11-item list of places to edit, an ADR update, the epic's closing regression | writing.md allows paths "in technical notes", story.md bans them: contradiction; no labels |
| Out of scope explicit | "no new repository and no feature freeze" buried in notes | no Out of scope section in story.md |
| Word budget ~350 visible words, sentences <=25 words, no parentheses or dashes, abbreviations defined | ~420 words, parentheses, em dashes, undefined "Kotlin part" | writing.md has a loose 400-word limit only |

## Notes

## Must not break
If split coverage breaks (epic AC -> story AC recorded with keram-state ac --parent, checked by `keram-state check <run> split`), split-epic stops working. Check: split.md still records child ACs with --parent and the coverage matrix; `make check` passes (state tests cover the coverage check). Project rules (`product.rules`) still replace Keram's defaults.

## Decisions (user)
- D-1: ACs AC-1..AC-5 confirmed; out of scope: apollo-only rules (team codes, E2E criterion, Perses checklist). Source: user, 2026-12-30.
- D-2: Epic goes back to the old 5-section, ~450-word shape (AC-6). Source: user, 2026-12-30.

## Review log (round 1)
| 1 | epic.md:38 readiness blocks older-shape epics and the split eval fixture | general-purpose reviewer (code-review fallback) | blocking | high | fixed: either source counts |
| 1 | requirements-reviewer.md story/epic checks ignore project rules | reviewer | blocking | high | fixed: only for Keram defaults |
| 1 | acceptance-criteria.md epic 3–8 vs epic.md 3–7 | reviewer | blocking | high | fixed: 3–7 |
| 1 | reviewer can't run wc -w | reviewer | advisory | high | fixed: lead passes count in brief (review.md) |
| 1 | count method loose | reviewer | advisory | medium | fixed: exact method in writing.md |
| 1 | task/bug/spike load default story.md under project rules | reviewer | advisory | high | fixed: only without project story rules |
| 1 | split coverage source unnamed | reviewer | advisory | high | fixed: coverage matrix in ## Split proposal |
| 1 | example: agent docs = process work; undefined PR, APK, SDK, ADR; step 4 vs AC 4 | reviewer | advisory | high | fixed |
| 1 | spike keeps its own Out of scope section | reviewer | advisory | medium | kept: a spike's exclusions are part of its question |
| 1 | refine mode looks for NFRs/risks in epic text | reviewer | advisory | high | fixed: points to Epic context |
