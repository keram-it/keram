---
name: split-epic
description: Split an approved epic into vertically sliced INVEST stories with traceable acceptance criteria and a coverage matrix proving every epic criterion is covered. Use when asked to split, break down or decompose an epic into stories.
disable-model-invocation: true
argument-hint: <epic key | local epic slug> [--depth …] [--run <id>]
---

# split-epic

Run the product hub in mode **split-epic** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

No story file is written before the split proposal is approved (G3), and nothing reaches the tracker except through G5.
