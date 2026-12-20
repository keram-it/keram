---
name: refine-epic
description: Critically review an existing epic and its stories. Validates business value, clarity, scope, completeness, feasibility, testability, edge cases, NFRs, dependencies and risks, maps every epic acceptance criterion to the stories that deliver it (met, covered, partial, gap), and flags duplicated or out-of-scope work. Produces findings and proposed changes; changes nothing without approval. Use when asked to refine, review, audit or check an epic, or whether its stories cover it.
argument-hint: <epic key | local epic slug> [--depth …] [--run <id>]
---

# refine-epic

Run the product hub in mode **refine-epic** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Business requirements are never changed silently: every change is a proposal the user approves (G4), and nothing reaches the tracker except through G5.
