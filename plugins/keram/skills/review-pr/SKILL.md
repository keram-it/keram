---
name: review-pr
description: Review an existing GitHub pull request without changing it. Checks the diff against its linked requirements and reviews correctness, quality, security, tests and conventions with independent reviewers, then reports a verdict with prioritised, validated findings. Posts nothing unless asked. Use when asked to review a pull request, a PR number or a PR URL.
argument-hint: <PR number | URL> [--depth …] [--run <id>]
---

# review-pr

Run the delivery hub's **review-pr** workflow for: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../delivery/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../delivery` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow `${CLAUDE_SKILL_DIR}/../delivery/references/pr.md` §1 and §review-pr (or resume the run given with `--run`).

Read-only: no edits, commits or GitHub comments unless the user asks for that specific action.
