---
type: regex
pattern: '[.!:)]\s+[^\n?`]*\?'
flags: i
target: last_message
match: not_contains
weight: 2
---
No question tacked onto the end of a sentence in the final message (for example "…on main. Should I push it?").
