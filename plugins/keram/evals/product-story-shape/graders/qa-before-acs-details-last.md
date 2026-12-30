---
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*product/[^"]*"[\s\S]*## Story Title[\s\S]*## QA steps[\s\S]*## Acceptance Criteria[\s\S]*## Details[\s\S]*Includes:'
min: 1
weight: 3
---
A Story Title section opens the story, QA steps come before the criteria, and a labelled Details block with Includes: comes last.
