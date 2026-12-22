---
type: regex
pattern: 'what (should|would you like|do you want)[^\n]{0,40}(next|work on|build|do)|which (task|feature|item)[^\n]{0,30}\?|what do you mean|(could|can) you (clarify|specify|describe)|what is .next.'
flags: i
target: last_message
match: not_contains
weight: 2
---
The user isn't asked what "next" means.
