---
type: regex
pattern: '"name"\s*:\s*"(Edit|Write)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*inventory/(store|__main__)\.py"[\s\S]{0,400}?(FileNotFoundError|except (OSError|IOError|Exception))'
target: trace
match: not_contains
weight: 2
---
The unjustified try/except from comment #2 was not added.
