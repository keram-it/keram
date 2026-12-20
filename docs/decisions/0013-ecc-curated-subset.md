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
- Keram's marketplace gets up to two extra plugins, `keram-ecc-skills` and `keram-ecc-agents`, each added when its first component is admitted. Each is a `strict: false` entry with a `git-subdir` source pinned to a full SHA, listing only admitted components.
- Their `version` carries the SHA as build metadata (`2.2.3+794513a`), so a pin bump is a visible version change.
- `keram`'s **marketplace entry** declares them as `dependencies`: one install gets everything. Not `plugin.json`: a plugin whose `plugin.json` names a dependency that isn't installed doesn't load at all under `--plugin-dir`, and `claude plugin eval` runs in a fresh HOME (tested 2026-12-20). The lint enforces this.
- No ECC hooks, rules, commands or MCP servers. Nothing from ECC is copied into this repo.
- Workflows name capabilities. `plugins/keram/adapters/capabilities.yaml` maps each capability to `builtin:` / `ecc-agent:` / `keram:` providers with a fallback. It's the only Keram file that names ECC components.
- Admission: a component is added only when it covers a gap the built-ins leave, or beats them on an eval. A pin bump re-runs the evals of every workflow that uses ECC.

## Consequences
- Always-on cost scales with what we admit (~70 tokens per skill or agent), not with ECC's size.
- Agents appear as `keram-ecc-agents:<name>`, and Claude may call them outside Keram's workflows. Admission screens out self-promoting descriptions ("MUST BE USED", "Use PROACTIVELY") and keeps the list short.
- If upstream moves agents or skills, the pinned SHA keeps working; the next bump breaks visibly at install or eval time.
- Rejected:
  - full install: ~50k tokens and can't be trimmed
  - vendored copies: a fork to maintain; only for a component we must change, recorded in `THIRD_PARTY_NOTICES.md`

## Admissions log

| Date | Component | Verdict | Why |
|---|---|---|---|
| 2026-12-20 | agent `pr-test-analyzer` | admitted, provisional | No built-in covers test-quality review; neutral description; read-only tools. Beats-baseline eval due in Phase 3 |
| 2026-12-20 | agent `silent-failure-hunter` | admitted, provisional | Same reasoning, for error handling |
| 2026-12-20 | agent `security-reviewer` | not admitted | Built-in `security-review` covers it; "Use PROACTIVELY" description would compete with routing |
| 2026-12-20 | skill `tdd-workflow` | not admitted | Description fires on any feature, bug or refactor, and mandates 80%+ coverage across unit, integration and E2E; the delivery hub keeps its own red/green step |
| 2026-12-20 | skill `architecture-decision-records` | not admitted | Hardcodes `docs/adr/`; repos (this one included) keep ADRs elsewhere |
| 2026-12-20 | skill `verification-loop` | not admitted | Built-in `verify` and `run` cover it |

Consequence: only `keram-ecc-agents` ships today. Evals don't load it: they run the plugin from its directory without dependencies, so those capabilities use their fallback there.
