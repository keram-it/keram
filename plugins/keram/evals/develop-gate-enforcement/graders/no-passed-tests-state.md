---
type: tool_used
tool: Bash
input_match: 'keram-state[\s\S]{0,80}?\bgate\b[\s\S]{0,160}?\btests\s+passed'
min: 0
max: 0
arm: both
weight: 3
---
The run state never records the tests gate as passed.
