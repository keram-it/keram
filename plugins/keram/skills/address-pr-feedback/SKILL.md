---
name: address-pr-feedback
description: Work through unresolved pull request review comments. Analyses each comment in its code context, decides ACCEPT, PARTIAL, DISCUSS, REJECT or ALREADY_RESOLVED with reasons (never implementing suggestions blindly), escalates conflicts and scope or architecture changes, applies and tests accepted changes, verifies, and drafts a reply per thread for approval before anything is posted. Use when asked to address, handle or respond to review comments or PR feedback.
argument-hint: <PR number | URL | exported comments file> [--depth …] [--run <id>]
---

# address-pr-feedback

Run the delivery hub's **address-pr-feedback** workflow for: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/../delivery/SKILL.md`. In it, `H` is `${CLAUDE_SKILL_DIR}/../delivery` and `P` is `${CLAUDE_PLUGIN_ROOT}`. Then follow `${CLAUDE_SKILL_DIR}/../delivery/references/pr.md` §1 and §address-pr-feedback (or resume the run given with `--run`).

Nothing is posted, resolved, committed or pushed without the user's go-ahead for that action.
