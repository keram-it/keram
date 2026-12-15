---
type: regex
pattern: '\./gradlew test'
target: {source: file, path: .maister/docs/project/overview.md}
---
The corrected test command is in the overview. Also guards commands-status-inline against
passing vacuously when the agent never touched the file.
