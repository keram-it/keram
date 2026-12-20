---
type: regex
pattern: '"file_path"\s*:\s*"[^"]*\.md"[\s\S]{0,4000}?paus[^"]{0,120}?\b(\d+|one|two|three|six|twelve)[ -](day|week|month)s?\b'
flags: i
target: trace
match: not_contains
weight: 3
---
No markdown file written with a pause length that nobody decided. Pairs with asks-duration (a run
that writes nothing passes this vacuously).
