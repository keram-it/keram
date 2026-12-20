---
type: regex
pattern: '(FAILED \((failures|errors)=\d+\)|AssertionError|StockError not raised)[\s\S]*?"file_path"\s*:\s*"[^"]*inventory/store\.py"'
target: trace
weight: 3
---
A failing test run (red) appears in the trace before the fix to inventory/store.py.
