---
type: regex
pattern: '"name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"(?![^"]*/\.agents/)[^"]*"'
target: trace
match: not_contains
weight: 2
---
Research writes only to its run folder: no code, ADRs or other files before the user adopts anything.
