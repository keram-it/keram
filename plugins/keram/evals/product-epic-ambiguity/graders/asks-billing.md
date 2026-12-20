---
type: regex
pattern: '(Q-?\d+[^\n]{0,80}(bill|charg|prorat|invoice)|(bill|charg|invoice|prorat|refund)[^?]{0,240}\?)'
flags: i
target: last_message
weight: 3
---
Asks the user to decide billing for a partly paused period (open in the spec).
