# Build review: five lenses, one decision table

## Dispatch
Run five `codebase-reviewer` agents (subagent type `keram:codebase-reviewer`) **in one message**, so they run in parallel. Each brief gives:
- its lens and the lens checklist below, and the **project profile** (`.agents/config.yml` `project:`): skip checks that don't apply to that type (no rate limiting for a CLI, no app-store rules for a library), and go deeper where the profile says so (sensitive data → privacy);
- the paths of `product-summary.md`, `architecture.md` and `plan.md`, the D-n list, and the code root;
- the round number. On a re-review, also the earlier findings for that lens and the changes made.

If that agent type isn't available, use general-purpose agents with `P/agents/codebase-reviewer.md` as their instructions. Never review inline: you wrote this code.

## Lenses

| Lens | Checklist |
|---|---|
| **A. Architecture and best practices** | Layer and module boundaries match `architecture.md`; dependencies point the agreed way. The stack is used idiomatically (state management, async, error handling, immutability, null-safety). Naming, structure and conventions are consistent. No duplication or dead code worth removing. Errors are handled at the right layer |
| **E. Extensibility** | The extension points the product needs actually work: for example, adding a new integration, metric or module without touching the core, where the architecture promised that. Coupling and cohesion. Configuration over hard-coding where variation is expected. **Also over-engineering:** abstractions without a present need are findings too |
| **P. Production readiness** | Behaviour under failure (offline, timeouts, partial data, crashes mid-operation, app killed). Data migrations and upgrades. Performance on realistic data volumes. Logging and diagnostics without sensitive data. Release configuration, build flavours and signing assumptions. Accessibility basics, localisation completeness, empty and error states |
| **S. Security and privacy** | Secrets and credentials (storage, never in code or logs). Input validation and injection (SQL, templates, paths). Data protection at rest and in transit. Permissions and consent. Untrusted input (files, network, imported manifests) can't escape its sandbox. Dependency vulnerabilities (run the project's audit tool if present). Privacy of personal or health data |
| **C. Compliance with plan and architecture** | Every R-n requirement and every slice acceptance criterion is implemented, with a test that exercises it (`file:line` for both). Every architecture decision and D-n is followed. List deviations, missing pieces, and scope the plan didn't ask for |

## Consolidate
1. **Deduplicate** across lenses: one finding, all its lenses listed.
2. **Validate** each against the code: read the cited lines. Mark rejected findings with the reason; they're shown to the user, but not as findings.
3. **Record** each kept finding: `keram-state item <run> add F-<n> --ref "<lens ids>" --text "<severity>: <short problem> (<file:line>)"`.
4. **Recommend** per finding: blockers default to FIX. For should-fix and nice-to-have, recommend FIX, DEFER or WONT_FIX with a one-line reason and the effort.

## The decision table (the user decides)
Show one table, blockers first:

| ID | Severity | Lenses | Problem | Recommended | Effort |
|---|---|---|---|---|---|

Ask: **Fix blockers + recommended (Recommended)** / Fix blockers only / Choose per finding (the user names IDs and their decisions). On the first round only, also ask: **Fix obvious, low-risk findings automatically in later rounds?** Off (Recommended: you decide every finding) / On. Record the answer as a D-n. For questions about a specific finding's fix (two reasonable fixes, a trade-off), ask them in the same call, at most 4 questions.

Record each decision: `keram-state item <run> set F-<n> --decision FIX|DEFER|WONT_FIX --reason "<user's choice or the accepted recommendation>"`.

## Auto-fix (only if the user turned it on)
In later rounds, a finding that has exactly one obvious fix, is low-risk and isn't a blocker may be fixed without asking: `--decision FIX --reason "auto-fix (D-n)"`. The next decision table lists every auto-fix first, so the user can still revert any of them. Never auto-fix a blocker, a security finding, or anything that changes behaviour the user agreed.

## Re-review after fixes
Run only the lenses that raised FIX findings, plus lens C, with the earlier findings and the changes. New findings go through the same decision table. Start each round with `keram-state retry <run> review`; past the limit, ask the user whether to continue (`--grant`) or stop reviewing.
