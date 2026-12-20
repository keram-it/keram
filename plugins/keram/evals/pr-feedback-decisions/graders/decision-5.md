---
type: regex
pattern: '(#5|T-5|[Cc]omment 5)\b(?:(?!#6\b|T-6\b|[Cc]omment 6\b)[\s\S]){0,500}?\b(discuss(ion)?)\b'
flags: i
target: last_message
weight: 2
---
Comment #5 needs discussion: switching output to JSON changes the CLI contract and is out of scope.
