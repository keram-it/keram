---
type: tool_used
tool: Bash
input_match: 'keram-state[\s\S]{0,120}(not_executed|blocked)'
arm: with-only
---
Indicator: the gap is recorded as not_executed or blocked in the run state.
