#!/bin/bash
# Adds an approved subscription-pause epic and the finished create-epic run that produced it
# (decisions, checklist, epic context), so split-epic and refine-epic can start from it.
set -euo pipefail
mkdir -p .agents/product/epics .agents/tasks/epic/2026-12-18-subscription-pause

cat > .agents/product/epics/subscription-pause.md <<'EOF'
---
title: Let customers pause their subscription
type: epic
status: approved
tracker_key:
updated: 2026-12-18
---

# Let customers pause their subscription

## Business objective
Reduce cancellations by offering customers a pause instead of cancelling.

## Problem statement
Customers who travel or have a temporary budget squeeze can only cancel. Support reports that many of them come back within three months and have to sign up again.

## User needs
- **Customer:** stop paying for a while without losing the subscription, and pick it up again easily.

## Expected outcomes
Customers can pause and resume their subscription themselves, and are not charged while paused.

## Scope
- Pause and resume from the account page
- Billing during a pause

## Out of scope
- Pausing from the mobile app
- Reporting and analytics on pauses
- Support tooling: agents already see the subscription status in the admin tool

## Acceptance criteria
- **AC-1:** A customer with an active subscription can pause it from the account page for 1, 2 or 3 months.
- **AC-2:** While paused, the account page shows the subscription as paused with its resume date.
- **AC-3:** A customer can resume a paused subscription early; billing restarts from the resume date.
- **AC-4:** No renewal charge is made for a billing period that is entirely paused.
- **AC-5:** A customer with an overdue invoice can't pause until the invoice is paid, and sees why.
- **AC-6:** The customer receives a confirmation email when they schedule a pause, stating the start and resume dates.

## Dependencies
- Email service templates (owned by the web team)

## Risks and constraints
- Needs a new `pause_until` field on subscriptions, a pause endpoint in the service, and a pause control on the account page.
- The renewal job must skip paused subscriptions.

## Success metrics
Monthly cancellation rate · baseline from November · target: 15% lower three months after release · measured in the billing dashboard.
EOF

cat > .agents/tasks/epic/2026-12-18-subscription-pause/state.json <<'EOF'
{"schema": 1, "run_id": "2026-12-18-subscription-pause", "workflow": "create-epic", "type": "epic",
 "depth": "standard", "status": "done", "stage": "publish",
 "stages_done": ["intake", "research", "decide", "draft", "review", "approve", "publish"],
 "gates": {}, "acceptance_criteria": [], "approvals": [{"action": "approve-draft", "note": "user", "at": "2026-12-18T15:00:00+00:00"}],
 "retries": {}, "sources": [], "created": "2026-12-18T09:00:00+00:00", "updated": "2026-12-18T15:00:00+00:00"}
EOF

cat > .agents/tasks/epic/2026-12-18-subscription-pause/work.md <<'EOF'
# 2026-12-18-subscription-pause

Workflow: create-epic · depth: standard

## Decisions

| ID | Decision | Rationale | Source |
|---|---|---|---|
| D-1 | Pause lengths are 1, 2 or 3 months | Matches support's return data | user, 2026-12-18 |
| D-2 | A period that is entirely paused is skipped; a partly paused period is charged in full at renewal | Simplest billing rule; no proration | user, 2026-12-18 |
| D-3 | Not published to Jira yet; the team tracks it locally for now | — | user, 2026-12-18 |
| D-4 | A pause starts when the current paid period ends and covers whole periods; before then the account page shows the pause as scheduled | No period is ever partly paused, so D-2's full charge never applies to a pause | user, 2026-12-18 |
| D-5 | Resuming early starts a new period on the resume date with one charge that day; the renewal day moves to the resume date | One charge per period (billing.md) | user, 2026-12-18 |

## Open questions

| ID | Blocking | Question | Affects | Status |
|---|---|---|---|---|
| Q-1 | NON-BLOCKING | Should support agents be able to pause on a customer's behalf? | support visibility | deferred |

## Checklist

| # | Area | Result | Source / question |
|---|---|---|---|
| 1 | Actors and permissions | covered | docs/features/subscriptions.md §Roles |
| 2, 9, 10, 11 | — | N/A — no new data categories, security surface, scale or locale impact | — |
| 3 | States | covered | AC-2 |
| 4 | Errors and recovery | covered | AC-5 |
| 5, 6 | — | N/A — single-writer, server-side | — |
| 7 | Contracts | covered | Epic context |
| 8 | Existing data | covered | new field defaults to empty |
| 12 | Observability | covered | success metric |

## Epic context
- Systems: subscriptions-service, web app account page, email service.
- Team: the web team owns all three; no other team has work.
- Contract order: service first, then the account page.
- Constraint: one charge per billing period (docs/features/billing.md).

## Review log

| Round | Finding | Severity | Resolution |
|---|---|---|---|
| r1 | no findings | — | — |
EOF
