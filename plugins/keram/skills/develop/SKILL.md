---
name: develop
description: Implement a feature, fix a bug or refactor code end to end, from a Jira issue, pasted requirements or a plain description. Discovers the codebase and acceptance criteria, plans when the change warrants it, implements with tests, runs independent review with a bounded repair loop, functionally verifies each acceptance criterion with recorded evidence, and reports with a suggested PR description and QA handoff. Use when asked to implement, build, fix or refactor something in this codebase.
argument-hint: <issue key | requirements | description> [--depth lightweight|standard|complex] [--run <id>]
---

# develop

Run the delivery hub for: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../delivery/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../delivery` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its stage table from `references/discover.md` (or from the stage of the run given with `--run`).

Nothing is committed, pushed or sent to the tracker without the user's go-ahead for that action.
