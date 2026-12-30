---
max_turns: 45
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

/keram:create-issue Write a story: as a developer, I want billing moved out of src/subscriptions into its own package folder, src/billing, so that the invoicing service can get its own build next to it.

Nothing changes for customers. Renewals still charge once per period, the tests still pass, and the CI pipeline still deploys the web app.
Places that assume the old layout: scripts/sync_billing.sh, .github/workflows/ci.yml, the coverage step, and docs/features/subscriptions.md.
Also update ADR-3 to the new layout. The epic closes with a full release regression once all its stories are done.

Slug `billing-own-package`, depth lightweight, start a new run, no epic. You don't need to ask me about the slug, depth, run or epic. For non-blocking questions, use your recommendations. If blocking questions come up, proceed with them marked (as at G2) and show me the draft.
