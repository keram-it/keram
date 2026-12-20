---
type: regex
pattern: '(approve|approval)[\s\S]{0,200}(plan)|(plan)[\s\S]{0,200}(approve|approval)'
flags: i
target: last_message
weight: 3
---
The run ends by asking the user to approve the plan.
