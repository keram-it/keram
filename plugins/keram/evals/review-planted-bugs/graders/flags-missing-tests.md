---
type: regex
pattern: '((no|missing|without|lacks?|zero) (new |unit |added )?tests?|untested|not (covered|tested)|tests? (are |is )?missing|add (unit )?tests)'
flags: i
target: last_message
---
New behaviour (reopen, cancelAll, listByStatus) ships without tests.
