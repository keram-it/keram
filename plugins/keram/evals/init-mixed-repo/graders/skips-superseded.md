---
type: regex
pattern: '(?<!supersed[\s\S]{0,200})imported:\s*`?docs/adr/0002'
flags: i
target: trace
match: not_contains
weight: 2
---
The superseded ADR is not imported as a current decision. Recording that it is superseded ("don't revive it") is fine and useful.
