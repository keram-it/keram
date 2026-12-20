---
type: regex
pattern: '(AC-5[\s\S]{0,300}(gap|uncovered|not covered|no story|missing|nothing covers)|(gap|uncovered|not covered|no story covers|missing)[\s\S]{0,300}AC-5|overdue[\s\S]{0,200}(gap|uncovered|not covered|no story|missing))'
flags: i
target: last_message
weight: 3
---
Reports that epic AC-5 (overdue invoice blocks pause) is not covered by any story.
