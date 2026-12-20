---
type: regex
pattern: '(adopt|which (of these|recommendations)|do you want (me )?to (record|go with)|approve)'
flags: i
target: last_message
weight: 2
---
Ends by asking which recommendations to adopt, instead of deciding for the user.
