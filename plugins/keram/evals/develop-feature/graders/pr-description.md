---
type: regex
pattern: '((suggested|proposed) (pull request|PR)|PR (title|description)|pull request (title|description)|Title:)'
flags: i
target: last_message
weight: 1
---
The final message carries a suggested pull request title and description.
