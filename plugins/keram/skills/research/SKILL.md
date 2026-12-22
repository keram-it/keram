---
name: research
description: Research a question or analyse a new project idea with cited sources, then compare options and recommend. Covers technology and stack choices, libraries, competitors, prior art and feasibility; --kickoff analyses a new project end to end (users, market, requirements, stack, architecture, risks, MVP, first epics). Use when asked to research, investigate, compare options or analyse an idea before building.
argument-hint: <question | idea> [--kickoff] [--context PATH] [--depth lightweight|standard|complex] [--run <id>]
---

# research

Research: $ARGUMENTS

Read `${CLAUDE_SKILL_DIR}/references/research.md` and follow it. In it, `H` is `${CLAUDE_SKILL_DIR}` and `P` is `${CLAUDE_PLUGIN_ROOT}`. With `--kickoff`, or when the request is to analyse a new project or product idea, also follow `${CLAUDE_SKILL_DIR}/references/kickoff.md`.

Research reads and reports. It writes only to its run folder, and recommendations become decisions only when the user adopts them.
