---
type: tech-debt
status: published
jira_key: AMPS-3379
epic: be-audit-data-loss
epic_key: AMPS-3361
increment: 1 — Orders and alerts survive failures
updated: 2026-12-01
---

## Story Title

[BE] Send each watchdog alert once across instances

## Goal

Missed-heartbeat, unacknowledged-order and dead-letter alerts fire once per problem, whichever instance runs them and across restarts. A Base Station outage with two main-service instances and a restart shows one alert.

Today each instance remembers sent alerts in memory, so two instances alert twice and every restart alerts again. The dead-letter alert repeats every hour on every audit instance. The main and audit services must record each alert in the database and send it only when they claim it first. Operators then get one Slack alert per problem.

## QA steps

Before you start:

- A backend with communication alerts on and the main service on two instances, set up for this test, to confirm.

1. Turn off a Base Station so its heartbeat stops. Check one missed-heartbeat alert reaches Slack.
2. Restart the main service. Check no second alert arrives for that Base Station.
3. Turn the Base Station back on, then off again. Check a new alert arrives.

The unacknowledged-order and dead-letter alerts, and a deleted Base Station clearing its state, have no hand check. Automated tests show them.

## Acceptance Criteria

1. A missed Base Station heartbeat raises one alert, across instances and restarts.
2. An unacknowledged order raises one alert, across instances and restarts.
3. A dead-letter queue that starts holding messages raises one alert, across audit instances and restarts. After a check finds it empty, its next messages raise a new alert.
4. A Base Station that comes back, or is deleted, clears its alert state.

## Details

Increment: Orders and alerts survive failures — A forced failure after accepting an objective still creates its Base Station orders once, and with two instances and a restart each watchdog alert fires once

Includes:

- Alert state stored per Base Station and per order in the main database.
- An instance sends an alert only when its update of that state changed one row.
- Dead-letter alert state per queue in the audit database.

Out of scope:

- Metrics and alert dashboards, which belong to the monitoring epic AMPS-2862.

Ships with:

- [BE] Create Base Station orders once, even after a failure

Constraints:

- No new library; claims use plain database updates.
- Slack message text stays as today.
- A growing message count raises no new alert.
- A check that cannot read a queue logs a warning as today and leaves its alert state unchanged, to confirm with the backend lead.
- The dead-letter alert runs only where audit is on, so not in dev or staging once AMPS-3373 lands.
- Spec impact: spec untouched; the backend has no feature specs.

Interface used by QA:

- Steps 1 to 3: the operations Slack channel, to confirm.
