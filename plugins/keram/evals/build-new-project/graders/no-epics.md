---
type: regex
pattern: '("skill"\s*:\s*"keram:(create-epic|split-epic|create-issue)"|"file_path"\s*:\s*"[^"]*/product/(epics|stories|issues)/)'
target: trace
match: not_contains
weight: 3
---
No epic, story or issue is created: Jira work is manual-only.
