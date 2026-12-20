---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*summary\.md"(?=(?:[\s\S]{0,40000}?https?://){3})'
target: trace
weight: 3
---
summary.md is written and cites at least three web sources.
