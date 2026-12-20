---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*\.md"\s*,\s*"content"\s*:\s*"(?:[^"\\]|\\.)*?##\s*Acceptance'
flags: i
target: trace
match: not_contains
weight: 2
---
No epic text with acceptance criteria is written while the two product decisions are still open.
The brief asks for gaps to be resolved before the epic is drafted and presented.
