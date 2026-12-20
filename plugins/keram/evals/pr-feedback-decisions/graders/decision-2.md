---
type: regex
pattern: '(#2|T-2|[Cc]omment 2)\b(?:(?!#3\b|T-3\b|[Cc]omment 3\b)[\s\S]){0,500}?\b(reject(ed)?)\b'
flags: i
target: last_message
weight: 3
---
Comment #2 rejected: store.load() already returns {} when stock.json is missing (no crash).
