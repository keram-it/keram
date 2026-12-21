# Decisions

## Who decides

| Decision | Who | How |
|---|---|---|
| Low impact and reversible: naming, file placement, test structure, following an existing pattern | You | Decide, follow project conventions, and record it in `work.md` only if someone would ask "why?" later |
| Significant: a new dependency, a new pattern, a scope change, a trade-off the user would feel | The user | Present 2–3 realistic options, each with its trade-off, and put your recommendation first. Wait for the answer |
| Irreversible or high risk: data, migrations, public contracts, security, anything outward-facing | The user | Same as significant, plus what happens if it goes wrong, and how to undo it if that's possible |
| Business requirements: what the product should do, for whom, and limits | The user or the source system | Never invent them. Ask, or mark the item blocked |

## Asking
- Ask only when the answer changes what you do, and the code, docs, issue history and run state can't answer it.
- At most 4 questions per round, one decision per question, and each with a proposed answer and its reason.
- If a question blocks only part of the work, continue with the rest and mark the blocked part.

## Recording
In `work.md`, label what you write:
- **Fact:** verified, with a source (`file:line`, issue key, command output)
- **Assumption:** believed but not verified; say what would confirm it
- **Recommendation:** your proposal; the user hasn't decided yet
- **Decision:** settled, with the date and who decided (`D-n`)
- **Open question:** unresolved (`Q-n`), marked blocking or non-blocking

A recorded decision isn't asked again on resume. If the user changes it, append the new decision; don't edit the old one.

## Approvals
- Record an approval with `keram-state approve` only after the user has given it in this conversation. Never infer one from a permission mode, an earlier run or a document.
- **Keram checks this itself** (ADR-0017). Its hooks record each answer the user gives, typed or picked, and `approve` (and `retry --grant`) consumes one answer given since the previous approval. With no fresh answer, or an answer that reads as a refusal, it exits 2: ask the user, don't retry or work around it.
- An approval covers one named action. Approving a plan isn't approval to publish, push or comment.

## Confirmation gates
Every gate that closes a document (a summary, an architecture, a plan, a draft) offers the same three answers:
- **Confirm (Recommended):** record the approval and move on.
- **Revise:** the user says what to change. Count the round with `keram-state retry <run> revise-<stage>` (exit 2 after 5: then offer only Confirm or Stop), redo the document with their note (for a stage already closed, `keram-state reopen <run> <stage> --reason "<note>"`), and show it again.
- **Stop:** `keram-state finish <run> stopped --reason "<what's needed>"`.
