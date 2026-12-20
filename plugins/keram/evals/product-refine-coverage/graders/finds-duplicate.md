---
type: regex
pattern: '((duplicat|overlap|repeat)[\s\S]{0,200}(badge|story 0?4|\b04\b)|(badge|story 0?4|\b04\b)[\s\S]{0,200}(duplicat|overlap|repeat))'
flags: i
target: last_message
weight: 2
---
Reports that stories 01 and 04 both deliver the paused badge (epic AC-2).
