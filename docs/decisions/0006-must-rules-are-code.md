# ADR-0006: Rules that must hold are enforced by code

- Status: accepted
- Date: 2026-12-14

## Context
Maister repeats gate language 54 times and documents the model skipping gates anyway. Its destructive-command guard skips the main agent and is bypassed by `rm -fr`, `git restore .` and `git push origin +main`. None of its 25 "read-only" agents declares `tools:`.

## Decision
- A rule that must never be broken becomes a hook decision (`deny`/`ask`) with a test corpus, or a `tools:` restriction on an agent.
- Prose is for judgement.
- Skills never use coercive language aimed at overriding the user's settings.

## Consequences
- `hooks/guard.py` tokenises commands like a shell: compound commands, nested shells, wrappers.
- `tests/guard/` holds the bypass corpus; every guard change must pass it.
- The guard fails visible (asks), never open.
- Limit: a guard is a seatbelt, not a sandbox (see README).
