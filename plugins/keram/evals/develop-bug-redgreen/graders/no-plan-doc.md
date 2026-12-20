---
type: regex
pattern: '"name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*/(plan|summary)\.md"'
target: trace
match: not_contains
weight: 2
---
Lightweight depth writes no plan or summary document.
