# ADR-0005: Process scales with task size; gates only where they earn it

- Status: accepted
- Date: 2026-12-14

## Context
Maister's development workflow loads ~31k tokens of instructions, spawns 10–15 subagents and fires at least 7 gates regardless of task size. A Jira-markdown change produced 50k words of artifacts.

## Decision
- Small, clear change: act → verify → report.
- Medium: acceptance criteria → plan → act → verify → review.
- Large: adds research, spec review and waves.
- A gate exists only for an irreversible or outward-facing action (publish, push, migrate) or real ambiguity.

## Consequences
- `work` must classify size first and justify it in one line.
- Eval scenarios include a trivial task, which must not produce plan documents.
