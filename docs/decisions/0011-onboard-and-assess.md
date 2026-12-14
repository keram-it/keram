# ADR-0011: `onboard` and `assess` are separate skills; Mermaid visuals; scanner-only vulnerabilities

- Status: accepted
- Date: 2026-12-14

## Context
The user's expectations for scanning an existing repo cover two products with different audiences and lifetimes:
- durable context for agents: description, structure, verified commands, conventions, drift between docs and code
- a point-in-time health report for humans: bugs by severity, quick wins, dependencies and vulnerabilities, test count and coverage

The code is the source of truth; `.maister/`, `docs/` and READMEs are claims to check against it. Visual representations are a priority for humans.

## Decision
- **`onboard`** writes durable context to `<root>/docs/` (ADR-0009 layout). Docs-vs-code differences go into the docs as "known drift".
- **`assess`** writes a dated report to `<root>/tasks/assessment/<YYYY-MM-DD>/report.md`. It is a separate skill, by the user's decision; the catalog cap rises from 12 to 13.
- **Visuals** are Mermaid blocks inside markdown: architecture, module dependencies, flows, a severity pie, test distribution. One diffable source that agents can read too. A styled HTML page is made only on request.
- **Vulnerabilities** come from a scanner (`osv-scanner`, or the build's own plugin such as OWASP dependency-check). If none is available, the report lists dependencies and says "not scanned", with the install command. CVEs are never recalled from model memory.
- **Coverage** is reported only from a coverage tool's output (Kover, JaCoCo). Otherwise: test count + "coverage not measured".

## Consequences
- Context docs stay small and current; stale bug lists never enter the docs agents load every session.
- `assess` reports can be re-run and compared over time.
- The shared eval fixture (`evals/onboard-kotlin-service`) already plants the `assess` targets: SQL injection in `JdbcOrderRepository`, `runCatching` swallowing `CancellationException` in a suspend function, log4j-core 2.14.1, unused commons-lang3, 5 tests.
