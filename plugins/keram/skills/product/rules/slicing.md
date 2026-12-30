# Splitting an epic (Keram default)

Used when the project has no split rules of its own.

## Vertical slices
A story delivers a thin, end-to-end piece of the outcome that a user or tester can observe on its own. **Never slice by technical layer** ("backend API", "database", "UI screen"): none of those delivers value alone, and none can be accepted alone.

Ways to slice vertically, in rough order of usefulness:
- **Workflow steps:** create before edit before delete.
- **Business rule variations:** the simple rule first, the exceptions later.
- **Happy path first,** then error and edge paths.
- **Data variations:** one input type, then more.
- **Interface:** one entry point (one platform or channel), then others.
- **Defer performance:** make it work, then make it fast, as separate stories when the fast part is big.

When team boundaries force a split (separate backend and app teams), each team's story still ends in something observable: an API a tester can call with a documented result, or a screen against a real or stubbed contract. The two ship together, recorded as `Ships with`.

## INVEST
Each story is:
- **Independent:** deliverable without waiting on stories in the same increment, apart from declared `Ships with`;
- **Negotiable:** states the outcome, not the solution;
- **Valuable:** a stakeholder would care that it's done;
- **Estimable:** the team knows enough to size it; if not, a spike comes first;
- **Small:** fits one iteration;
- **Testable:** ACs pass `acceptance-criteria.md`.

## Increments
Group stories into increments, each a demoable step with a one-line demo statement: "A buyer can pause a subscription from the account page; billing skips the paused months." The first increment is the thinnest slice that proves the outcome end to end.

## Enablers and spikes
- **Enabler:** technical work with no direct user value that a later story needs (infrastructure, a migration, a shared component). Name the first story that needs it. Allowed only when folding it into that story would make the story too big.
- **Spike:** a time-boxed investigation for an unknown that blocks estimation or slicing. Output: a decision or recommendation with evidence. It goes first, before the stories that depend on it.

## Coverage
- **Every epic AC** is covered by at least one story AC, recorded in the coverage matrix and the run state (not in the story text), or by a **cross-story verification scenario**: a named end-to-end check that runs once several stories are done, for an epic AC no single story can prove.
- **No story AC without an epic AC** unless it's a necessary sub-behaviour of one. Anything else is scope creep: remove it or raise it as a question.
- **No duplicated functionality** across stories. Two stories delivering the same behaviour are merged, or one drops it.
- **Dependencies point backwards** in delivery order. A story never depends on a later one. A cycle means the slicing is wrong.

## Split review checklist
- [ ] every story is a vertical slice; none is named or scoped by layer
- [ ] every story passes INVEST; sizing doubts are recorded as questions
- [ ] increments have demo statements; the first is end-to-end
- [ ] enablers and spikes are justified, with the story that needs them
- [ ] every epic AC covered by a story AC or a cross-story scenario (the coverage matrix)
- [ ] no out-of-scope or duplicated work
- [ ] dependencies point backwards; no cycles
