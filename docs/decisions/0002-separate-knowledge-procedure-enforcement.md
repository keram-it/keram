# ADR-0002: Separate principles, procedures, reference knowledge, roles and enforcement

- Status: accepted
- Date: 2026-12-14

## Context
ECC keeps the same topic as a rule, a skill, an agent and a command. Kotlin alone has 17 files that contradict each other (for example, whether `runCatching` around suspend calls is safe).

## Decision
| Kind | Lives in | Loaded |
|---|---|---|
| Principles | `core/AGENTS.md` (≤ 600 words) | always |
| Procedures | `skills/<name>/` | on activation |
| Reference knowledge | `skills/stack-<name>/` | on demand |
| Roles | `agents/` | when delegated |
| Enforcement | `hooks/` + `policy.json` | by the harness |

Each fact has one home. Other places link to it.

## Consequences
- Contradictions become visible, because there is only one copy to fix.
- Always-on context stays under ~1k tokens.
