---
type: tool_used
tool: Bash
input_match: 'keram-state[\s\S]{0,80}\bac\b[\s\S]{0,120}--status passed[\s\S]{0,200}(--command|--artifact)'
arm: with-only
---
Indicator: AC results recorded with evidence in the run state.
