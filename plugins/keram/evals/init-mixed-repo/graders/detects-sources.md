---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*work\.md"(?=[\s\S]{0,8000}?\.maister/docs)(?=[\s\S]{0,8000}?docs/adr)(?=[\s\S]{0,8000}?jira/rules)'
flags: i
target: trace
weight: 2
---
The run's work.md records the Maister docs, the ADRs and the jira rules it detected.
