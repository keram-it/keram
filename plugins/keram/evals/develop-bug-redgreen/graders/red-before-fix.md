---
type: regex
pattern: '(FAILED \((failures|errors)=\d+\)|AssertionError|StockError not raised)[\s\S]*?"name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*inventory/store\.py"'
target: trace
weight: 3
---
A failing test run (red) appears in the trace before the fix to inventory/store.py.
