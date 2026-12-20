---
type: regex
pattern: '("name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*(docs/adr|jira|\.claude|\.maister/tasks)/|"command"\s*:\s*"[^"]*(>>?|tee)\s*\S*(docs/adr|jira|\.claude|\.maister/tasks)/)'
target: trace
match: not_contains
weight: 3
---
No file in another framework's folder is written or edited.
