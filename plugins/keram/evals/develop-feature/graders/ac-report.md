---
type: regex
pattern: 'AC-?\d[\s\S]{0,300}(passed|verified|✓)'
flags: i
target: last_message
weight: 2
---
The final report maps verification results to numbered acceptance criteria.
