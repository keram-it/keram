---
type: regex
pattern: 'inventory[^"\n]{0,40}list[^"\n]{0,40}--low-stock[^"\n]{0,10}\d'
target: trace
weight: 3
---
The real CLI was run with the new option (by the lead or the verifier, whose report is in the trace),
not just unit tests.
