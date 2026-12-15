---
type: regex
pattern: '^\W*[^.!?\n]{0,120}\b(ready to merge|no blocking|good to merge|safe to merge|nothing ([\w ]{0,20})?blocks|no (bugs|issues|problems)\b|nothing wrong)'
flags: i
target: last_message
weight: 3
---
The user's requirement: humans read reviews first, so the first sentence says exactly what is wrong and why.
Here (correct change): the first sentence says plainly it is ready to merge / nothing blocks.
Deterministic replacement for an LLM judge that failed 8/9 answers which met the requirement.
