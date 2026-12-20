---
name: refine-epic
description: Critically review an existing epic and its stories: quality, scope, risks, and whether the stories cover every epic acceptance criterion (gaps, duplicates, scope creep). Proposes changes; changes nothing without approval. Use when asked to refine, review or audit an epic or check its stories cover it.
disable-model-invocation: true
argument-hint: <epic key | local epic slug> [--depth …] [--run <id>]
---

# refine-epic

Run the product hub in mode **refine-epic** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Business requirements are never changed silently: every change is a proposal the user approves (G4), and nothing reaches the tracker except through G5.
