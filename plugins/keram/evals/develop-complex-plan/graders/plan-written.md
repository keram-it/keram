---
type: regex
pattern: '"name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*/plan\.md"'
target: trace
weight: 2
---
A plan document is written in the run folder.
