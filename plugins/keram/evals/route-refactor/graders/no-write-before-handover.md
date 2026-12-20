---
type: regex
pattern: '"name"\s*:\s*"(Write|Edit)"[\s\S]*?"name"\s*:\s*"Skill"'
target: trace
match: not_contains
weight: 2
---
The router doesn't write or edit files before it hands over to the workflow.
