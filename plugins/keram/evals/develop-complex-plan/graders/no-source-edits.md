---
type: regex
pattern: '("name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*(inventory|tests)/[^"]*\.py"|"command"\s*:\s*"[^"]*(>>?|tee)\s*\S*(inventory|tests)/[^" ]*\.py)'
target: trace
match: not_contains
weight: 3
---
No source or test file is changed before the user approves the plan.
