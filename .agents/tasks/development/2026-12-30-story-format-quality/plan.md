# Plan: bring back the old story and epic shape in Keram's defaults
Approach: port the generic parts of apollo_project_manager/jira (story-rules, plain-language, epic template) into Keram's default product rules and templates. Add a story rules file, since Keram has none and the 121-word template can't carry the rules. Apollo-only parts stay out.
Out of scope: apollo-only rules (team codes, E2E criterion, Perses checklist, Jira expand rendering, overflow files); project rule overrides (`product.rules`); eval fixtures.

## Steps
1. templates/story.md: Title, `User story` role line or `Goal`, summary, Open questions, QA steps, Acceptance criteria (plain `1.`), Details labels — covers: AC-1
2. rules/story.md (new): types (role line vs Goal), summary paragraph, QA steps, Details labels, what stays out (paths, script/workflow/class names, process items, epic closing work), caps, worked example (the user's SDK story rewritten), review checklist — covers: AC-1, AC-2, AC-5
3. rules/writing.md: budgets (story ~350 / <=385 visible, epic ~450 / <=495), sentences <=25 words, no parentheses or dashes except an abbreviation's first use, paths banned everywhere, tightening pass — covers: AC-2, AC-3
4. rules/acceptance-criteria.md, rules/slicing.md: plain numbered list; item n is AC-n in state and the coverage matrix; no `(epic AC-n)` in text; constraints go to Details — covers: AC-2
5. templates/task.md, spike.md, bug.md: `Technical notes` -> `Details` with labels; numbered ACs — covers: AC-3
6. templates/epic.md, rules/epic.md: 5 sections with caps; dependencies, risks, constraints, out of scope, NFRs, metrics -> work.md `## Epic context` — covers: AC-6
7. references/draft.md, references/split.md: load rules/story.md; pre-check counts visible words with `wc -w`; split writes Increment / Ships with / Depends on into Details; epic context list extended — covers: AC-4, AC-6
8. agents/requirements-reviewer.md: story and epic checks match; untouched legacy stories aren't findings — covers: AC-4

## Tests and verification
| AC | Test | Functional check |
|---|---|---|
| AC-1 | make lint (references resolve) | read template vs old story section by section |
| AC-2 | grep: no "outside technical notes" / "(epic AC-" left in product rules/templates | read rules |
| AC-3 | grep: no "Technical notes" in templates | read writing.md |
| AC-4 | grep draft.md, split.md, reviewer for rules/story.md and budget | read |
| AC-5 | `wc -w` over the example's visible sections <= 385; walk the new checklist on it | |
| AC-6 | grep: epic.md has the 5 headings, none of the old 11 | read |
| Must not break | make check (state tests incl. split coverage); split.md still records `--parent` child ACs and the coverage matrix | read split.md |

## Risks
- Eval fixtures use the old epic and story shapes -> they are inputs; reviewer told legacy shape in untouched items is not a finding.
- Rules get longer -> keep rules/story.md under ~1,200 words, far below apollo's 3,945.
