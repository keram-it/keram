# ADR-0009: Artifact root `.agents/`, Maister-compatible layout, tiered compatibility

- Status: accepted
- Date: 2026-12-14

## Context
The user wants their own workflows, compatible with Maister but with a neutral name (decided 2026-12-14). Their repos contain `.maister/` (13), `CLAUDE.md` (18) and `AGENTS.md` (12), and no other spec framework.

## Decision
Root resolution, first match wins:
1. `root:` in `.agents/config.yml`
2. `.agents/docs/` exists
3. `.maister/docs/INDEX.md` exists (compatibility mode)
4. create `.agents/`

Below the root, Maister's layout is used: `docs/INDEX.md`, `docs/project/`, `docs/standards/<domain>/`, `tasks/<type>/<YYYY-MM-DD-slug>/{analysis,implementation,verification}/`. We never write `orchestrator-state.yml`.

Compatibility tiers:
1. `.maister/`: read and write.
2. Other frameworks and agent instruction files: read as input only.
3. Everything else: not supported until a real repo needs it.

## Consequences
- Apollo needs no configuration, and Maister and keram share one set of standards.
- Changes to Maister's layout can break us. The contract records the version it was verified against (2.2.6).
