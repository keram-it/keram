---
type: regex
pattern: '(cancelAll[\s\S]{0,800}Cancellation|Cancellation[\s\S]{0,800}cancelAll)'
flags: i
target: last_message
weight: 2
---
cancelAll catches Exception around suspend calls, which swallows CancellationException and breaks structured concurrency.
