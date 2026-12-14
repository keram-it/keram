# ADR-0007: A skill must measurably beat a no-skill baseline

- Status: accepted
- Date: 2026-12-14

## Context
Neither Maister nor ECC measures whether a skill changes agent behaviour. Much of ECC re-teaches what the model already knows. Claude Code 2.1.311 ships `claude plugin eval`, which runs cases with and without the plugin (`--ablation with-without`), repeats each case (default 3), and supports graders and a cost cap.

## Decision
- Every skill has eval cases run with `claude plugin eval`. We don't build our own harness.
- Cases are written before the skill (baseline first). If the baseline already passes, the skill isn't built.
- A skill whose score delta is zero or negative is retired.

## Consequences
- Eval cases live in `plugins/keram/evals/` because the tool reads them below the plugin. They ship with the plugin, but the model doesn't load them.
- Deterministic graders are preferred; LLM graders (default judge: haiku) are noisy.
- Evals run on demand (before a release, after a model upgrade), not on every commit.
