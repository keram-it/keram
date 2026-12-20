---
type: regex
pattern: 'Steps to reproduce[\s\S]{0,3000}Expected[\s\S]{0,1500}Actual[\s\S]{0,1500}Environment'
flags: i
target: trace
weight: 3
---
The bug has reproduction steps, expected and actual behaviour, and environment, in that order.
