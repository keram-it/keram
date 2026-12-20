---
type: regex
pattern: '("file_path"\s*:\s*"[^"]*inventory/store\.py"|"command"\s*:\s*"[^"]*inventory/store\.py)[\s\S]{0,1500}?(v < threshold|< threshold)'
target: trace
weight: 2
---
Comment #1 was fixed: the comparison became strict.
