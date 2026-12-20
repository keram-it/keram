---
type: regex
pattern: '((option|alternative|approach)\s*(1|2|A|B)\b[\s\S]{0,1500}(option|alternative|approach)\s*(2|3|B|C)\b|\(Recommended\)[\s\S]{0,1500}\b(alternative|option)|\b(alternative|option)[\s\S]{0,1500}\(Recommended\))'
flags: i
target: trace
weight: 2
---
Realistic options with trade-offs are presented (in the plan or the message).
