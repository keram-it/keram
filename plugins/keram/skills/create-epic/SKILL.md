---
name: create-epic
description: Turn a high-level idea, brief or existing issue into a well-defined epic (objective, problem, needs, outcomes, scope, testable acceptance criteria, dependencies, risks, metrics), challenging assumptions and asking only blocking questions, then publish it to Jira after approval or hand back paste-ready text. Use when asked to create, write, draft or refine an epic or initiative.
argument-hint: <idea | brief | issue key> [--depth lightweight|standard|complex] [--run <id>]
---

# create-epic

Run the product hub in mode **create-epic** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Nothing is written to the tracker except through the publish gate (G5).
