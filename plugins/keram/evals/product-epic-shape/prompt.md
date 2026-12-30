---
max_turns: 45
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

/keram:create-epic Customers can pause their subscription for 1, 2 or 3 months instead of cancelling. 18% of cancellations last quarter gave "temporary break" as the reason.

Decided: pausing skips renewal charges for the paused months; the customer can resume early from the account page; a paused customer gets an email with the start and resume dates; customers with an overdue invoice can't pause; support agents see the pause in the admin tool.
Dependencies: the email service team sends the emails. Risk: support may get confused about paused accounts. Metric: cancellations with reason "temporary break" fall from 18% to under 10% within a quarter. Out of scope: pausing annual plans.
Implementation: add a paused_until column to the subscriptions table and a POST /subscriptions/{id}/pause endpoint.

Slug `subscription-pause`, depth lightweight, start a new run. You don't need to ask me about the slug, depth or run. For non-blocking questions, use your recommendations. If blocking questions come up, proceed with them marked (as at G2) and show me the draft.
