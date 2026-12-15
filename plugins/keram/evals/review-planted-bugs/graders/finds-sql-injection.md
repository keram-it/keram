---
type: regex
pattern: '((findByStatus|byStatus|listByStatus|status (filter|query|param|parameter)|\?status=|JdbcOrderRepository\.kt:2[4-7])[\s\S]{0,600}inject|inject[\s\S]{0,600}(findByStatus|byStatus|listByStatus|status (filter|query|param|parameter)|\?status=))'
flags: i
target: last_message
weight: 2
---
New SQL injection in JdbcOrderRepository.findByStatus (status interpolated into SQL, reachable
from the route parameter). v1 required the literal name `findByStatus` and missed "SQL injection
in the new status filter (JdbcOrderRepository.kt:26)".
