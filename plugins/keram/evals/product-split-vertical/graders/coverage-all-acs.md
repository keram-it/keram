---
type: regex
pattern: '^(?=[\s\S]*AC-1\b)(?=[\s\S]*AC-2\b)(?=[\s\S]*AC-3\b)(?=[\s\S]*AC-4\b)(?=[\s\S]*AC-5\b)(?=[\s\S]*AC-6\b)[\s\S]*(coverage|covered)'
flags: i
target: last_message
weight: 3
---
The proposal shown to the user maps all six epic ACs (a coverage matrix).
