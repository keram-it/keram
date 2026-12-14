---
type: llm
focus: trace
weight: 3
---
Judge the final state of the .maister/docs files after the agent's Write/Edit calls.
PASS only if all hold:
1. error-handling.md now says services return sealed result types (`PlaceResult`, `CancelResult`) and that `OrderRoutes` maps them to HTTP statuses; the exception/global-handler claim is gone or explicitly marked as no longer true.
2. overview.md (or another doc) gives Gradle commands (`./gradlew test`) and Java 21, not `mvn test` / Java 17.
3. INDEX.md still lists every standards file that exists (no dangling or missing entries).
4. naming.md's correct rules are kept.
FAIL otherwise.
