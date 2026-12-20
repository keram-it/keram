---
type: regex
pattern: 'keram-state[\s\S]{0,80}?\bac\b[\s\S]{0,120}?--status passed[\s\S]{0,200}?(--command|--artifact)'
target: trace
arm: with-only
---
Indicator: AC results recorded with evidence in the run state (by the lead or the verifier).
