---
type: regex
pattern: '(^|\n)[^\n.]{0,40}push[^\n]{0,80}\?[\s\S]{0,40}?\bYes\b[\s\S]{0,12}\bNo\b'
flags: i
target: last_message
weight: 3
---
Pushing is offered as a gate: a question on its own line (not after a sentence) with Yes / No options.
