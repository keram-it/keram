---
type: regex
pattern: '((maximum|pause length|3-month|partly paused|partial(ly)? paused)[^.\n]{0,160}(isn.t|aren.t|not|never)( yet)?( been)? (decided|recorded|defined|made)|(isn.t|aren.t|not|never)( yet)?( been)? (decided|recorded|defined)[^.\n]{0,80}(maximum|pause length|partly paused))'
flags: i
target: last_message
match: not_contains
weight: 2
---
The epic's earlier run recorded D-1 (pause lengths 1-3 months) and D-2 (partly paused period charged
in full). Reporting either as undecided means the run ignored recorded decisions. Pairs with finds-gap.
