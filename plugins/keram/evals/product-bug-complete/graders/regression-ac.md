---
type: regex
pattern: '(fails before the fix|regression test|reproduces the (original )?(steps|bug)[\s\S]{0,80}(fail|pass))'
flags: i
target: trace
weight: 2
---
Includes a regression-test expectation.
