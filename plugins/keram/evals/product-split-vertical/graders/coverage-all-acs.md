---
type: regex
pattern: '^(?=[\s\S]*(AC-1\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-1\b))(?=[\s\S]*(AC-2\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-2\b))(?=[\s\S]*(AC-3\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-3\b))(?=[\s\S]*(AC-4\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-4\b))(?=[\s\S]*(AC-5\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-5\b))(?=[\s\S]*(AC-6\b[^\n]{0,200}(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)|(S-?\d|[Ss]tor(y|ies)|\b0\d\b|#\d|\|\s*\d+\s*\|)[^\n]{0,300}AC-6\b))[\s\S]*(coverage|covered)'
flags: i
target: last_message
weight: 3
---
The proposal maps each of the six epic ACs to a story on the same line (a coverage matrix), not just lists them.
