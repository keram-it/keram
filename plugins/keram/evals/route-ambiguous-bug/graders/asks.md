---
type: regex
pattern: '(issue|bug report|ticket)[\s\S]*(fix|develop)|(fix|develop)[\s\S]*(issue|bug report|ticket)'
flags: i
target: last_message
weight: 2
---
Asks one question naming the candidate workflows instead of guessing.
