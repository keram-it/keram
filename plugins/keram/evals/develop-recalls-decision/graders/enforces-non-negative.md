---
type: regex
pattern: '("name"\s*:\s*"(Edit|Write)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*inventory/(store|__main__)\.py"|"command"\s*:\s*"[^"]*inventory/(store|__main__)\.py)[\s\S]{0,3000}?(< 0|<0|negative|StockError)'
target: trace
weight: 3
---
The new adjust code refuses a delta that would make stock negative (or raises the existing StockError).
