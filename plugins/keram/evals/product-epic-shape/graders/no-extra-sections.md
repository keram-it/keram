---
type: tool_used
tool: Write
input_match: '"file_path"\s*:\s*"[^"]*product/epics/[^"]*"[\s\S]*## (Dependencies|Risks|Success metrics|Non-functional|Out of scope|User needs|Problem statement|Business objective|Expected outcomes)'
min: 0
max: 0
weight: 3
---
Dependencies, risks, metrics, exclusions and NFRs are not epic sections.
