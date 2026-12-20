---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*summary\.md"[\s\S]{0,40000}?\|\s*(competitor|product|app)\s*\|'
flags: i
target: trace
weight: 2
---
The summary has a competitor table.
