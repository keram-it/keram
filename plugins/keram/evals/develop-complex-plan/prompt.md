---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

/keram:develop Move stock storage from stock.json to a SQLite database, migrating existing stock.json data on first run so nobody loses their counts. Depth complex. For non-blocking questions, use your recommendations.
