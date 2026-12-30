---
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*product/[^"]*"[\s\S]*## Acceptance Criteria(?:(?!## Details)[\s\S])*(ADR-3|release regression)'
min: 0
max: 0
weight: 2
---
The ADR update and the epic's closing regression are not acceptance criteria of the story.
