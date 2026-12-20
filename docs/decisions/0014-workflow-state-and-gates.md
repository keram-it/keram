# ADR-0014: Workflow state on disk, gates checked by a script

- Status: accepted
- Date: 2026-12-20

## Context
Workflows span sessions and must be resumable and inspectable. Neither "the model says it's done" nor Maister's prose gates are reliable (audit §1.3 #2). Apollo's `work.md` model works for product runs. ADR-0009 fixes the artifact root and a Maister-compatible task layout.

## Decision
**Location.** A run folder at `<root>/tasks/<type>/<YYYY-MM-DD-slug>/` (ADR-0009 layout).
- `<type>` is one of `epic`, `issue`, `development`, `pr-review` or `pr-feedback`.
- Every run creates its folder, lightweight included (changed 2026-12-20, Phase 3). The gate checks are what stop "done" being claimed without evidence, and that mustn't be skipped for small tasks. A lightweight run writes only `state.json` and a short `work.md`, with no plan or other documents.

**Files.**
- `state.json`: machine-owned. It holds workflow, depth, stage, gate statuses, retry counters, sources with fingerprints, and the trace. It is never Maister's `orchestrator-state.yml`.
- `work.md`: human-readable. It holds decisions (D-n), open questions (Q-n), the review log and the PR comment ledger.
- Other artifacts only when the depth needs them.

**Git.** Run folders aren't committed. On first use, if `<root>/tasks/` isn't ignored, the workflow proposes the `.gitignore` line; it doesn't add it silently. Approved product drafts go to a committed path from project config.

**Status vocabulary.**
- `passed`
- `failed`
- `not_applicable`, with a reason
- `not_executed`, with a reason
- `blocked`, with the blocker
- `needs_approval`

**Gates.**
- `plugins/keram/gates.json` lists entry and exit criteria per workflow stage, each marked mandatory or depth-dependent.
- `scripts/keram-state check <stage>` (stdlib Python, no network) exits non-zero when:
  - a mandatory gate isn't `passed`/`not_applicable`
  - an acceptance criterion has no evidence
  - `passed` lacks a command and exit code
  - a reason is missing
  - a retry limit is exceeded

**Traceability.** The trace links epic AC → story AC → files/commits → evidence (command, exit code, artifact path, time). It stores ids and pointers, not copies of source text.

**Change during pause.** `sources` records Jira `updated`, git `HEAD` and base, and a hash of pasted input. `keram-state resume` compares them:
- requirements changed → reopen requirements and mark dependent decisions stale
- code changed → re-discover the touched paths. Evidence is tied to a fingerprint of the working tree (HEAD + diff + untracked files, excluding the Keram root), so evidence recorded before any later edit no longer counts and `check` fails until the check is re-run

**Retries.** The review/repair loop stops after 2 rounds by default, then escalates to the user.

**Enforcement beyond the script.** Guard rules deny outward writes (PR comments, reviews, merges, Jira writes) unless the run records approval for that action (Phase 4). A blocking Stop hook is added only if evals show the model skipping `check`.

## Consequences
- Resume works from cold context; the script, not the model, decides whether a stage may close.
- The script is a new piece of code with its own unit tests (`tests/state/`).
- Apollo's `jira/work/<slug>/work.md` maps onto `work.md`; its `## Runs` table becomes `state.json`.
- JSON, not YAML, for `state.json` and `gates.json` (changed 2026-12-20 while building Phase 1): the script is stdlib-only, and Python's stdlib has no YAML parser. Both files are machine-owned; people read them through `keram-state show`.
