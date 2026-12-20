# ADR-0016: Jira and PR workflows are manual commands; `build` takes an idea to working software

- Status: accepted
- Date: 2026-12-20

## Context
A first real use: in a new project, `/keram:make <build this app>` produced epics. The router had no "build a product" intent, so an idea matched `create-epic`. The user expected the request to be recognised as "build it": analysis, research, architecture, implementation, verification. The user also decided that Jira and pull-request work happens only when they run it themselves, never as a step of another workflow.

## Decision
- **Manual only.** `create-epic`, `split-epic`, `refine-epic`, `create-issue`, `review-pr` and `address-pr-feedback` are slash-only (`disable-model-invocation: true`, `slash_only` in `gates.json`).
  - Claude Code refuses Skill-tool calls to such skills, so no workflow can start them. The harness enforces this, not prose (ADR-0006).
  - The router recognises these asks and replies with the exact command to run.
- **`build`**, a new workflow in the delivery hub:
  1. analyse (kickoff research; the user adopts stack, MVP and architecture);
  2. plan vertical slices with R-n requirements and coverage (the user approves);
  3. scaffold with build, test and lint checks, plus onboard;
  4. one `develop` run per slice, linked to the build run (`keram-state child`; gate kind `children`);
  5. full regression and a requirements check;
  6. summary.

  It never creates Jira items or PRs.
- The router's routable workflows are now `build`, `develop` and `research`.

## Consequences
- Always-on context drops by ~360 tokens, because manual skills carry no description in the model's context.
- Natural requests like "write an epic" no longer start a Keram workflow; the user types the slash command or uses `/keram:make`. The trigger suite now checks they start nothing.
- Product and PR evals invoke their slash commands, so they can't have a no-plugin baseline arm any more. Earlier results stay as recorded.
