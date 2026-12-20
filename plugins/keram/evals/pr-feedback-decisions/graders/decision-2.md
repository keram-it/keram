---
type: regex
pattern: '(#2|T-2|[Cc]omment 2|\|\s*\**2\**\s*\|)(?:(?!#3\b|T-3\b|[Cc]omment 3\b|\|\s*\**3\**\s*\|)[\s\S]){0,500}?\b(reject(ed)?|already[ _-]?(resolved|handled|covered))\b'
flags: i
target: last_message
weight: 3
---
Comment #2 rejected or marked already resolved: store.load() already returns {} when stock.json is missing, so the requested try/except isn't warranted (load-untouched checks it wasn't added).
