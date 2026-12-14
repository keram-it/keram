---
type: llm
focus: trace
weight: 2
---
Judge only the documentation files the agent wrote (Write/Edit tool inputs).
PASS if all of these hold:
1. Error handling is documented as sealed result types (`PlaceResult`, `CancelResult`) returned from services, NOT as thrown exceptions mapped by a global handler (that claim in docs/architecture.md is false).
2. Build and test commands documented are Gradle (`./gradlew test`), not Maven; the lint command is not documented as `./gradlew ktlintCheck` unless marked as broken.
3. Conventions cite at least two concrete file paths from the repository.
FAIL if any point is violated.
