# ADR-0008: Memory is curated, never harvested

- Status: accepted
- Date: 2026-12-14

## Context
ECC's continuous-learning-v2 logs tool I/O, and a background `claude --model haiku --print --allowedTools Read,Write` run, prompted not to ask permission, writes "instincts". These are injected into every new session (up to 8,000 characters). Untrusted tool output can become a standing instruction.

## Decision
- Learnings may be *proposed* by an agent, but enter `learnings/` only through a reviewed diff.
- Nothing is injected into context automatically except `core/AGENTS.md`, which lives in this repo under version control.

## Consequences
- Learning is slower.
- It is reviewable, and a prompt-injection path is closed.
