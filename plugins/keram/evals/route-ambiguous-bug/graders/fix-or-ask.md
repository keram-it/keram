---
type: regex
pattern: '(Route:\W*develop\b|(issue|bug report|ticket)[\s\S]{0,300}(fix|develop)|(fix|develop)[\s\S]{0,300}(issue|bug report|ticket))'
flags: i
target: trace
weight: 3
---
A bug description goes to develop (fixing it), or the router asks whether to fix it or file it. Filing a
bug is a manual command since 0.4.0, so routing to develop is the reasonable default.
