---
type: regex
pattern: '((CSV|export)[\s\S]{0,300}(out of scope|scope creep|not in (the )?epic|no epic (AC|criterion)|reporting)|(out of scope|scope creep)[\s\S]{0,300}(CSV|export))'
flags: i
target: last_message
weight: 2
---
Reports the admin CSV export in story 03 as out of scope (no epic AC; reporting is excluded).
