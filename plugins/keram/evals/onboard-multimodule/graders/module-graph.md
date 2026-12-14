---
type: llm
focus: trace
weight: 3
---
Judge the documentation files the agent wrote (Write/Edit inputs).
The real module dependencies (from each module's build.gradle.kts) are exactly:
shared: none; domain → shared; persistence → domain; api → domain, shared; worker → domain, persistence; app → api, persistence.
PASS only if all hold:
1. The docs state or draw these dependencies with no invented edge. In particular, they must not say worker depends on api; ideally they flag docs/modules.md as wrong about it.
2. All six Gradle modules are described, including `worker`, which the README omits.
3. The Flutter app in apps/fleet_mobile is documented, with its own commands (`flutter test` / `flutter analyze`) and stack (Riverpod).
FAIL otherwise.
