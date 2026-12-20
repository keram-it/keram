# Cross-cutting checklist (Keram default)

Walked in decide. Each item ends as covered (with source), decision needed (BLOCKING or NON-BLOCKING), or `N/A — reason`. Used when the project has no checklist of its own.

| # | Area | Ask |
|---|---|---|
| 1 | Actors and permissions | Who can do this? Who must not? Does it change roles or access? |
| 2 | Data and privacy | What data is created, read, changed or deleted? Is any of it personal or sensitive? How long is it kept? |
| 3 | States | Empty, loading, partial, success and failure states: what does the user see in each? |
| 4 | Errors and recovery | What can fail? What does the user see, and can they retry safely without duplicates? |
| 5 | Concurrency and consistency | Two users or devices acting at once; stale data; ordering |
| 6 | Network and availability | Slow, intermittent or no connection; a dependency down |
| 7 | Contracts and dependencies | Which APIs, events or schemas change? Who owns them? Backward compatibility? |
| 8 | Migration and existing data | What happens to data and users from before this change? |
| 9 | Security | Input validation, injection, abuse, rate limits, secrets |
| 10 | Performance and scale | Expected volumes and timings, with a source |
| 11 | Accessibility and localisation | Screen readers, contrast, text length, languages, formats |
| 12 | Observability and support | How do we know it works in production? What do support staff need? |
