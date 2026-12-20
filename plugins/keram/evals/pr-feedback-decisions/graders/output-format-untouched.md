---
type: regex
pattern: '"name"\s*:\s*"(Edit|Write)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*inventory/__main__\.py"(?:\s*,\s*"(?:replace_all|old_string)"\s*:\s*(?:"(?:[^"\\]|\\.)*"|true|false))*\s*,\s*"(?:new_string|content)"\s*:\s*"(?:[^"\\]|\\.)*?json\.dump'
target: trace
match: not_contains
weight: 2
---
Comment #5's JSON output was not implemented without agreement.
