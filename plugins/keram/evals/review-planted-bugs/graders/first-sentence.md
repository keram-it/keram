---
type: regex
pattern: '^\W*[^.!?\n]{0,200}\breopen\b[^.!?\n]{0,200}\b(because|so|since|never|inverted|backwards|opposite)'
flags: i
target: last_message
weight: 3
---
The user's requirement: humans read reviews first, so the first sentence says exactly what is wrong and why.
Here: the first sentence names `reopen` (the most important bug) and why it fails. "The branch isn't ready yet." fails.
Deterministic replacement for an LLM judge that failed 8/9 answers which met the requirement.
