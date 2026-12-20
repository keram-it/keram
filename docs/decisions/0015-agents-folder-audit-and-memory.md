# ADR-0015: `.agents/` is the committed audit trail and the workflows' memory

- Status: accepted
- Date: 2026-12-20
- Supersedes: plan decision Q4 ("gitignored run state, committed drafts") and the gitignore proposal in ADR-0014.

## Context
The user wants to keep what the earlier approach (and Maister's `.maister/`) gave them: a folder in the repo that records what was decided and why, doubling as documentation, so that workflows get smarter over time instead of starting cold. ADR-0009 already defines the root (`.agents/`, or `.maister/` in compatibility mode). Until now, run folders under `<root>/tasks/` were meant to be gitignored, and runs only consulted earlier runs on the same subject.

## Decision
- **Committed, by default:** everything under `<root>/`.
  - `docs/`: project docs and standards (`onboard`).
  - `product/`: drafts (product workflows).
  - `tasks/<type>/<date-slug>/`: one folder per run, holding `state.json` (gates, evidence, ledger), `work.md` (input, decisions, open questions, checklist, epic context, review log), `plan.md`, `summary.md`, `research/`, `review/`, `evidence/`, `replies/`.
- `keram-state init` warns when `<root>/tasks/` is gitignored, because the audit trail would stay local. It no longer suggests ignoring it.
- **Memory:** `keram-state recall <terms>` searches decisions, open questions, epic context, review logs and summaries across all runs. Product research, develop's discover and the PR workflows run it and treat recorded user decisions as settled context, citing them by run and D-n. A conflict with the current request becomes a question.

## Consequences
- **Curated, not harvested (ADR-0008 holds).** Only what workflows record during gated runs is stored: decisions the user made, questions, review outcomes and evidence. It's recalled on demand, never injected into every session. Recalled text is treated as data.
- **Repo size:** screenshots and logs in `evidence/` grow the repo. Teams that mind can ignore `evidence/` alone and keep the rest.
- **Secrets:** run files must stay free of secrets and personal data. The existing guardrails apply, and committing makes that rule matter more.
- **Commits:** workflows still never commit on their own. The run folder is committed with the change when the user commits.
