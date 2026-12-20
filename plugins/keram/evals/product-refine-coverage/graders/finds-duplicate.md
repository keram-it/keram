---
type: regex
pattern: '((duplicat|overlap|twice|both stor)[\s\S]{0,300}(badge|paused status|AC-2)|(badge|paused status)[\s\S]{0,300}(duplicat|overlap|twice|both))'
flags: i
target: last_message
weight: 2
---
Reports that stories 01 and 04 both deliver the paused badge (epic AC-2).
