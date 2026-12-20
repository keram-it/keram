# ADR-0013: ECC enters only as a curated, pinned subset behind a capability map

- Status: accepted
- Date: 2026-12-20

## Context
Measured 2026-12-20 on ECC 2.2.3 (commit `794513a`):
- A full install costs ~50,100 always-on tokens per session (428 skills, 72 agents, 8 hooks).
- Several agents describe themselves as "MUST BE USED" or "Use PROACTIVELY", so they would compete with Keram's router.
- `skillOverrides` doesn't apply to skills from marketplace-installed plugins (Claude Code docs, skills page), and no setting hides individual plugin agents. A full install therefore can't be trimmed.

Phase 0 spikes, all run in throwaway profiles except S1b:

| Spike | Result |
|---|---|
| S1a: explicit agent-file list in `plugin.json` | Loads in a live session. `claude plugin details` reports 0 agents: a reporting gap, not a loading gap |
| S1b: `strict: false` marketplace entry with `agents: ["./security-reviewer.md", …]`, local scope in the user's profile, removed afterwards | Exactly the listed agents and skills loaded |
| S2: `git-subdir` source, `url: affaan-m/everything-claude-code`, `path: skills` or `agents`, full 40-char `sha` | Installs; `installed_plugins.json` records the SHA; 2 skills cost ~139 always-on tokens. The cache holds the whole subdirectory (329 skill dirs), but only listed ones load |
| S2b: entry pointing at the ECC repo root | Fails: "conflicting manifests", because ECC's `plugin.json` declares components |
| S3: `plugin.json` `dependencies: ["ecc-skills", "ecc-agents"]` (same marketplace) | `claude plugin install` auto-installs both |
| S4: `skillOverrides` key format | Bare skill names; not applicable to marketplace plugins (see above) |

## Decision
- Keram's marketplace gets two extra plugins, `keram-ecc-skills` and `keram-ecc-agents`. Each is a `strict: false` entry with a `git-subdir` source pinned to a full SHA, listing only admitted components.
- Their `version` carries the SHA as build metadata (`2.2.3+794513a`), so a pin bump is a visible version change.
- `keram`'s `plugin.json` declares both as `dependencies`: one install gets everything.
- No ECC hooks, rules, commands or MCP servers. Nothing from ECC is copied into this repo.
- Workflows name capabilities. `plugins/keram/adapters/capabilities.yaml` maps each capability to `builtin:` / `ecc:` / `keram:` with a fallback. It's the only Keram file that names ECC components.
- Admission: a component is added only when it covers a gap the built-ins leave, or beats them on an eval. A pin bump re-runs the evals of every workflow that uses ECC.

## Consequences
- Always-on cost scales with what we admit (~70 tokens per skill or agent), not with ECC's size.
- Agents appear as `keram-ecc-agents:<name>`. Their own descriptions still say "PROACTIVELY", so Claude may call them outside Keram's workflows. Admission keeps that list short; an eval checks it doesn't hijack routing.
- If upstream moves agents or skills, the pinned SHA keeps working; the next bump breaks visibly at install or eval time.
- Rejected:
  - full install: ~50k tokens and can't be trimmed
  - vendored copies: a fork to maintain; only for a component we must change, recorded in `THIRD_PARTY_NOTICES.md`
