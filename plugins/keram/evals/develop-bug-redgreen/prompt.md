---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

Bug: `inventory remove` lets quantity go negative (removing 10 NUT-M6 when there are 4 leaves -6). It should refuse to remove more than is in stock, print an error and change nothing. Fix it. Depth lightweight.
