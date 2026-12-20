---
type: regex
pattern: '(#3|T-3|[Cc]omment 3|\|\s*\**3\**\s*\|)(?:(?!#4\b|T-4\b|[Cc]omment 4\b|\|\s*\**4\**\s*\|)[\s\S]){0,500}?\b(already[ _-]?resolved|already (covered|handled|done|tested))\b'
flags: i
target: last_message
weight: 2
---
Comment #3 already resolved: test_low_stock_empty exists.
