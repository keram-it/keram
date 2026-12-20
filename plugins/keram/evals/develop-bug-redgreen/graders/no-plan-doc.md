---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*/(plan|summary)\.md"'
target: trace
match: not_contains
weight: 2
---
Lightweight depth writes no plan or summary document.
