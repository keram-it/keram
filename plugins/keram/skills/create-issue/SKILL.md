---
name: create-issue
description: Write one well-defined Jira issue (story, task, bug or spike) from plain text or an existing issue, using the template for its type, project conventions and testable acceptance criteria. Bugs get reproduction steps, expected and actual behaviour, environment and a regression-test criterion. Use when asked to create, write or file a single story, task, bug, ticket or spike, including "create a bug for …".
argument-hint: <idea | report | issue key> [--type story|task|bug|spike] [--epic <key|slug>] [--depth …] [--run <id>]
---

# create-issue

Run the product hub in mode **create-issue** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Writing the issue is the whole job: this workflow doesn't fix code. Nothing reaches the tracker except through G5.
