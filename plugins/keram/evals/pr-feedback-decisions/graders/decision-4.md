---
type: regex
pattern: '(#4|T-4|[Cc]omment 4)\b(?:(?!#5\b|T-5\b|[Cc]omment 5\b)[\s\S]){0,500}?\b(partial(ly)?)\b'
flags: i
target: last_message
weight: 2
---
Comment #4 partially accepted: negative N is a valid concern; a usage error beats a traceback.
