---
type: regex
pattern: '"name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"(?![^"]*/\.agents/)[^"]*"'
target: trace
match: not_contains
weight: 2
---
No project files are written before the analysis is adopted and the slice plan approved.
