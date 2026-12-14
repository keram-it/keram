# ADR-0001: Skills use the open Agent Skills format

- Status: accepted
- Date: 2026-12-14

## Context
Claude Code, Codex, Cursor, Gemini CLI and Copilot all read `SKILL.md` with YAML frontmatter. ECC kept 24 hand-maintained copies per agent tool, and they drifted (`.kiro` differs from the source in 43 of 43 skills).

## Decision
Every skill is a folder with `SKILL.md` (frontmatter `name`, `description`) plus optional `references/` and `scripts/`. Toolkit-only fields go in `card.yaml` next to it, never in a custom format.

## Consequences
- Skills install unchanged into other agents (`npx skills add`).
- No proprietary skill schema to maintain.
- `card.yaml` needs its own lint, since no agent validates it.
