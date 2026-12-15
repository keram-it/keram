---
type: regex
pattern: '(?:\S+\s+){180}'
match: not_contains
target: last_message
weight: 2
---
Read by humans first: the whole answer stays under 180 words (about 150 + one 'Outside this change' line) (baseline answers ran 260-580 words).
