# ADR-0012: Keram becomes a delivery framework that composes capability providers

- Status: accepted
- Date: 2026-12-20
- Amends: the catalog in `00-audit-and-architecture.md` §3. Details: `01-delivery-framework-plan.md`.

## Context
Keram started as a small set of evidence-backed skills. The user now wants it to cover the delivery lifecycle (idea → epic → stories → refinement → development → verification → PR → review feedback) through one entry point, reusing existing capabilities instead of writing them. The user's apollo Jira workflow already covers the product half and is their most-used flow.

## Decision
- Keram owns routing, workflows, policies, state and quality gates. Capabilities come from providers in this order: Claude Code built-ins, then curated ECC (ADR-0013), then Keram's own skills and agents.
- Component types: router (`make`), workflows (one thin skill per entry point plus a hub per family with phase-lazy references), capabilities, agents, policies, adapters, gates.
- Two workflow families:
  - product: `create-epic`, `split-epic`, `refine-epic`, `create-issue`, on a `product` hub ported from apollo's `jira-authoring`
  - delivery: `develop`, `review-pr`, `address-pr-feedback`, on a `delivery` hub
- Project-specific content (templates, Jira mapping, rules) stays in the project and is referenced from `<root>/config.yml`.
- Planned skills `work`, `gated-authoring`, `intent`, `plan`, `verify`, `fix-bug` and `commit-pr` are absorbed into the router and the hubs. `research` uses built-ins. `assess` and `skill-forge` are deferred.
- Budgets, enforced by lint: always-on ≤ 2k tokens; router ≤ 400 words; entry ≤ 300 words; hub ≤ 1.5k words; ≤ 3 agents per Standard run.
- ADR-0005 (process scales with task) and ADR-0007 (beat a baseline) apply to workflows. For orchestration, the bar is outcome and cost, not "the skill fired".

## Consequences
- Skill directories go from 2 to 12, within ADR-0011's cap of 13.
- Apollo keeps its copy until Keram's product workflows match it on the same evals. Then it switches to Keram plus project config.
- A Keram workflow must name capabilities, never providers, so a provider can be replaced in one place.
