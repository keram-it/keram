---
name: create-issue
description: Write one Jira issue (story, task, bug or spike) with the template for its type and testable acceptance criteria; bugs get repro steps, expected vs actual, environment and a regression criterion. Use when asked to create or file a story, task, bug, ticket or spike.
disable-model-invocation: true
argument-hint: <idea | report | issue key> [--type story|task|bug|spike] [--epic <key|slug>] [--depth …] [--run <id>]
---

# create-issue

Run the product hub in mode **create-issue** with: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../product/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../product` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow its phase table from `references/intake.md` (or from the stage of the run given with `--run`).

Writing the issue is the whole job: this workflow doesn't fix code. Nothing reaches the tracker except through G5.
