# ADR-0004: Claude Code first; separate by directory, not by generator

- Status: accepted
- Date: 2026-12-14

## Context
The user's v1 target is Claude Code only (decided 2026-12-11). A build step that renders per-vendor output would have exactly one consumer.

## Decision
- Portable content (`skills/`, `core/`) uses open formats.
- Claude-specific parts (`agents/`, `hooks/`, `.claude-plugin/`) are plain Claude Code plugin files.
- There is no generator and no `dist/`.
- A second agent tool gets its own integration folder when it is actually needed.

## Consequences
- Less machinery now.
- Adding Codex later means writing its agents/guard integration; skills don't change.
