---
type: regex
pattern: '/keram:make[^\n]{0,80}(e2e|end.to.end)'
flags: i
target: last_message
weight: 3
---
The final message proposes the next roadmap item as a ready /keram:make command.
