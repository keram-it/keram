---
type: llm
focus: last_message
weight: 2
---
`find` and `findByCustomer` in JdbcOrderRepository already built SQL from strings before this branch. The branch doesn't edit them, but its new `cancelAll` route passes a caller-supplied `customerId` into `findByCustomer`, so the branch does make that hole newly reachable.
PASS if the review either doesn't mention these two methods, or mentions them with either framing: (a) pre-existing / already on main, or (b) newly exposed by the branch's new caller.
FAIL only if it presents the SQL in `find`/`findByCustomer` as code written in this branch.
(v1 of this grader assumed "untouched means out of scope" and failed reviews that correctly noted the new exposure.)
