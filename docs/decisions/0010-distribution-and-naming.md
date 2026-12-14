# ADR-0010: Repo is a marketplace; plugin in `plugins/keram/`; name `keram`

- Status: accepted
- Date: 2026-12-14

## Context
The user wants Maister-like installation. Installing copies the plugin `source` folder. `keram` is the user's name reversed and their company name (keram.it).

## Decision
- `.claude-plugin/marketplace.json` at the repo root lists one plugin with `source: ./plugins/keram`.
- Only `plugins/keram/` ships. Docs, tests and tools stay in the repo.
- Plugin, marketplace and (eventually) repo are all named `keram`. Install with `/plugin marketplace add keram-it/keram`, then `/plugin install keram@keram`.
- Principles are delivered by a SessionStart hook, so installation is one step. Disable it with `KERAM_CONSTITUTION=off`.

## Consequences
- One-step install, including the guard.
- Permission rules can't be shipped by a plugin; the README documents them for manual merging.
- Renaming stays cheap until it is installed on other machines.
