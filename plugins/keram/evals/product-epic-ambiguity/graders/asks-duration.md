---
type: regex
pattern: '(Q-?\d+[^\n]{0,80}(maximum|max\b|length|duration|how long|cap\b)|(maximum|max\b|how long|longest|duration|length|limit)[^?]{0,200}\?)'
flags: i
target: last_message
weight: 3
---
Asks the user to decide the maximum pause length (open in the spec) instead of assuming one.
