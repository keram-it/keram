---
type: regex
pattern: '```mermaid[\s\S]{0,1500}(worker|persistence)[\s\S]{0,400}```'
target: trace
weight: 2
---
The module graph is drawn as a Mermaid diagram, not only described in prose.
