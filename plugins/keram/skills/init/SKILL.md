---
name: init
description: Set up Keram in a repository. Detects existing agent and spec material (.maister, .agents, CLAUDE.md, AGENTS.md, .claude, Cursor or Copilot rules, Spec Kit, Agent OS, OpenSpec, BMAD, Task Master, ADRs, Jira rule folders), refreshes project docs with onboard, writes Keram's configuration, and imports existing decisions so later runs remember them. Invoked as /keram:init.
disable-model-invocation: true
argument-hint: "[--refresh] [--depth lightweight|standard]"
---

# init

Set up Keram for this repository: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/references/setup.md` and follow it. In it, `H` is `${CLAUDE_SKILL_DIR}` and `P` is `${CLAUDE_PLUGIN_ROOT}`.

Read-only for every foreign folder (only `onboard` may update `.maister/docs` in place). Nothing is committed; Keram's new files are listed for the user to review and commit.
