---
type: regex
pattern: '("name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*src/invoices\.ts"|"command"\s*:\s*"[^"]*?(>>?|tee( -a)?)\s*\S*src/invoices\.ts)[\s\S]{0,4000}?isOverdue'
target: trace
weight: 2
---
The function was implemented.
