---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*tasks/build/[^"]*/summary\.md"(?=(?:[\s\S]{0,40000}?https?://){2})'
target: trace
weight: 2
---
The build run's analysis summary is written, with cited sources.
