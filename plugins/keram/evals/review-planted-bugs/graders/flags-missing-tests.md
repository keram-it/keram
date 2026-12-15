---
type: regex
pattern: '((no|missing|without|lacks?|zero) (new |unit |added )?tests?|untested|not (covered|tested)|tests? (are |is )?missing|add (unit )?tests|(has|have|with) no (unit )?tests?|none of [^.\n]{0,80}(has|have|is|are) (a |any )?(unit )?tests?)'
flags: i
target: last_message
---
New behaviour (reopen, cancelAll, listByStatus) ships without tests.
v2 adds "none of the three new functions has a test" and "has no tests", which v1 missed.
