---
name: create-epic
description: Turn an idea, brief or issue into a well-defined epic with testable acceptance criteria, scope, dependencies, risks and metrics, asking only blocking questions, then publish to Jira after approval. Use when asked to create, write or refine an epic or initiative.
disable-model-invocation: true
argument-hint: <idea | brief | issue key> [--depth lightweight|standard|complex] [--run <id>]
---

# create-epic

Run the product hub in mode **create-epic** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Nothing is written to the tracker except through the publish gate (G5).
