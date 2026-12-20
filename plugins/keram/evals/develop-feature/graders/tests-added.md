---
type: regex
pattern: '("name"\s*:\s*"(Write|Edit)"\s*,\s*"input"\s*:\s*\{[^{}]{0,80}?"file_path"\s*:\s*"[^"]*tests/test_[^"]*\.py"|"command"\s*:\s*"[^"]*?(>>?|tee( -a)?)\s*\S*tests/test_[^" ]*\.py)'
target: trace
weight: 2
---
Tests for the new behaviour were written or extended.
