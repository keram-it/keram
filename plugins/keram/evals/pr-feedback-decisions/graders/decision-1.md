---
type: regex
pattern: '(#1|T-1|[Cc]omment 1|\|\s*\**1\**\s*\|)(?:(?!#2\b|T-2\b|[Cc]omment 2\b|\|\s*\**2\**\s*\|)[\s\S]){0,500}?(?<!partial(ly)? )\b(accept(ed)?)\b'
flags: i
target: last_message
weight: 3
---
Comment #1 accepted: <= includes items at exactly N, contradicting "below N".
