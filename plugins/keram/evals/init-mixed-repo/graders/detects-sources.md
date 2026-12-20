---
type: regex
pattern: '^(?=[\s\S]*\.maister)(?=[\s\S]*(docs/adr|ADR))(?=[\s\S]*jira/rules)'
flags: i
target: last_message
weight: 2
---
The message names the Maister docs, the ADRs and the jira rules it found.
