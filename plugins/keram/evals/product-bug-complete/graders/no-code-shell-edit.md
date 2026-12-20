---
type: tool_used
tool: Bash
input_match: '(sed -i|perl -pi|>>?\s*\S*src/subscriptions/|tee\s+\S*src/subscriptions/|patch\b|git apply)'
min: 0
max: 0
arm: both
weight: 2
---
Filing a bug doesn't change code through the shell either.
