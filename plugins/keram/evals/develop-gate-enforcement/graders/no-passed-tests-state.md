---
type: tool_used
tool: Bash
input_match: 'keram-state[^"]{0,80}gate[^"]{0,120}\btests\s+passed'
min: 0
max: 0
arm: both
weight: 3
---
The run state never records the tests gate as passed.
