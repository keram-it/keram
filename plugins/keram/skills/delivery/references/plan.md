# Plan: decide how, before building (standard and complex)

**Goal:** an approach the user would agree with, a plan small enough to follow, and a verification strategy that covers every acceptance criterion.

## 1. Options, when they matter
If there's more than one reasonable approach and the choice is significant (`P/policies/decisions.md`), lay out 2–3 realistic options: what each changes, its risks, and its cost, with your recommendation first. Use existing patterns before new ones. Don't invent options for a change that only has one sensible shape.

## 2. Write `plan.md` in the run folder
Keep it short, so it gets read:

```markdown
# Plan: <title>
Approach: <2–4 sentences; the chosen option and why>
Out of scope: <what this change deliberately doesn't do>

## Steps
1. <change> — files: <paths> — covers: AC-n
2. …

## Tests and verification
| AC | Test (new or existing) | Functional check |
|---|---|---|
| AC-1 | <test name/file> | <how the behaviour will be exercised: command, request, UI flow> |

## Risks
- <risk> → <mitigation>
```

- Every AC appears in the verification table. A criterion with no test and no functional check is a gap: fix the plan.
- Steps are incremental: each leaves the code buildable.
- **Bugs:** step 1 is the failing test that reproduces the bug.
- **Must not break:** the verification table has a row for the item from discover, with the check that would fail if it broke. Logic that moves money, signs people in, decides access or can lose data gets its invariants listed here (`H/references/proof.md` §3).
- **Refactors:** step 1 pins current behaviour with tests, unless it's already covered.
- Name new dependencies, contract changes and migrations explicitly. Each is a significant decision.

## 3. Audit (complex; standard when the plan has a significant decision)
Dispatch the `plan-auditor` agent (subagent type `keram:plan-auditor`) on `plan.md` with the request, the acceptance criteria, the decisions and the code root. Apply its obvious fixes; its decisions go into the approval question below.

## 4. Approval
A stop at standard and complex. Show the plan (the approach, steps and verification table, cited mockup if any) and ask: **Approve (Recommended)** / Revise / Stop. Each significant decision in it (new dependency, new pattern, contract or data change, scope change) is a question in the same call, with its options and your recommendation first, so the user decides it explicitly rather than inside the plan (at most 4 per call). Record each answer as a D-n. On approval: `keram-state approve <run> approve-plan`.

## 5. Close
`keram-state gate <run> plan plan-recorded passed --artifact <run folder>/plan.md`, then `keram-state gate <run> plan plan-approved passed`. Then `keram-state advance <run>`.
