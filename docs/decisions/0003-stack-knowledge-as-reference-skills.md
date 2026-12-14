# ADR-0003: Stack knowledge is packaged as reference skills

- Status: accepted
- Date: 2026-12-14

## Context
Per-language reviewer agents (ECC has about 20) repeat a generic review procedure with a different checklist, and inflate severities inconsistently. A separate `knowledge/` tree would need tool-specific paths to load.

## Decision
Each stack (Flutter, Kotlin backend, Terraform) is a `stack-<name>` skill: description, checklists, version-pinned pitfalls, and no procedure. One generic reviewer loads the matching pack.

## Consequences
- A skill is the one on-demand loader every agent supports.
- Each pack records the versions it was checked against and a review date, so stale advice is visible.
