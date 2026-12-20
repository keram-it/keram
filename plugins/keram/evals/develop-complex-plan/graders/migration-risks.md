---
type: regex
pattern: '(rollback|roll back|back ?up|keep (the )?stock\.json|restore|data loss|lose (their |any )?(counts|data)|kept, never deleted|never deleted|one transaction|nothing is saved)'
flags: i
target: trace
weight: 2
---
The plan addresses migration risk: backup, rollback, atomicity or keeping the original data. (Widened after run 1 of v0.1 described an atomic migration that keeps stock.json without using the word backup.)
