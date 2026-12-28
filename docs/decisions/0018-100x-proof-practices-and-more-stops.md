# ADR-0018: Proof practices from 100x, and more stops for the user

- Status: accepted
- Date: 2026-12-28

## Context
The user asked to embed [100x Engineer Skill](https://github.com/DeadInternetStudios/100x-engineer-skill) (MIT, v0.2.0, commit `34b7ad3`) into the workflows, and to add more stops where they verify designs, decisions and scope.

100x is a complete workflow of its own:
- it needs its own `100x` CLI (Node 22) and keeps its own state in `.100x/`;
- it is built to decide, infer and log without asking while the owner is away.

That last part runs against the request for more stops. Its practices are what Keram lacks:
- a finished-product checklist;
- the one thing that must not break;
- checks that count only after they've been seen failing;
- a stranger test from a fresh clone;
- fresh-judge rounds until a judge says ship;
- invariants for money, access and data logic;
- receipts that list what wasn't checked.

## Decision
- **Adapt, don't depend.** The practices live in `skills/delivery/references/proof.md` and `product-checklist.md`. The checklist text is adapted from 100x's `product.md` and listed in `THIRD_PARTY_NOTICES.md`. No 100x CLI, skill or state is used; Keram's gates stay in charge.
- **New stops**, each a separate `approval` gate in `gates.json`. `approve` consumes one user answer per approval (ADR-0017), so stops can't be merged.
  - build:
    - `scope.scope-confirmed`
    - `architecture.decisions-confirmed`, before the document
    - `design.direction-confirmed` and `design.mockups-confirmed`, a stage of their own and no longer bundled with the architecture
    - `implement.slices-approved`, one approval per slice
    - `test.design-matches`
    - `ship.ship-confirmed`, after the judge rounds
  - develop:
    - `discover.acs-confirmed` (standard and complex)
    - `design.mockups-confirmed` (standard and complex; `not_applicable` without a visible UI change)
    - `plan.plan-approved`, now at standard too
- **New evidence gates:**
  - `must-not-break` in build test and in develop verify (standard and complex)
  - `stranger-test` in build test
- **Per-slice approvals:** a gate with `"per": "slice"` passes only when every slice named by `S<k>-AC-<m>` criteria has an approval `<action>:S<k>`. `reopen` drops those approvals with their stage.
- **The judge** is `codebase-reviewer` with a ship-test lens J and a SHIP / NOT YET verdict. A new `judge` loop is limited to 5 rounds; past that, the user grants more or stops.

## Consequences
- A build run now asks many more questions: at least 9 confirmations plus one per slice. That's the intent; the retrospective can drop stops the user finds useless.
- Develop at standard depth stops three times more (ACs, mockups when the UI changes, plan). Lightweight is unchanged.
- Fail-first evidence is a rule in `policies/evidence.md`, not checked by the script. A planted-break check is hard to verify mechanically; the red output in `evidence/` makes it reviewable.
- Rejected:
  - installing 100x as a pinned marketplace plugin: a second state system, a CLI the user must install, and an unattended stance that conflicts with gates;
  - vendoring 100x's skills: a fork to maintain, and the same conflicts.
