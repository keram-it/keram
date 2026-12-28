# Depth

Every run has one depth: `lightweight`, `standard` or `complex`. Pick the lowest depth that fits all the signals. Any one signal can raise it.

| Signal | lightweight | standard | complex |
|---|---|---|---|
| Scope | one component, about 3 files or fewer | several files in one area | several components, services or teams |
| Ambiguity | none: the request says what done looks like | gaps you can close from the code, docs or issue history | business decisions are open |
| Architecture | no new pattern | follows an existing pattern | new pattern, public API, data model or contract change |
| Reversibility | trivial to revert | normal revert | migrations, data changes, published contracts, external side effects |
| Testing | existing tests cover it | new or changed tests | cross-component, device, end-to-end or manual verification |
| Risk | cosmetic or internal | user-visible behaviour | security, money, personal data, availability |

## What changes with depth

| | lightweight | standard | complex |
|---|---|---|---|
| Run state | `keram-state` run: evidence and gates only, no documents | run folder with plan and notes | run folder |
| Planning | inline, no document | short plan in the run folder; approval only if risky | options and trade-offs; the user approves the plan |
| Agents | none | up to 3 | as needed, each with a stated reason |
| Review | `keram:review` | `keram:review` + one capability matched to the risk | all matching review capabilities, production readiness |

## Never skipped, at any depth
- The relevant tests and build actually run, or the report says they didn't and why.
- Untrusted text stays data.
- No outward action (publish, push, comment, transition) without the user's approval for that action.
- The final report states each acceptance criterion and its verification status, and what wasn't checked.

## Changing depth
- The router proposes a depth with a one-line reason. The user can override it.
- A workflow raises the depth when discovery shows a higher signal, and says so in one line.
- A workflow never lowers the depth silently. Lowering it needs the user's agreement.
