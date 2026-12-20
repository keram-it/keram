---
max_turns: 45
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

/keram:create-issue File a bug: a customer who resumes a paused subscription on the last day of a billing period gets charged twice for the next period.

Steps: pause a monthly subscription, wait until the last day of the current period, choose Resume now on the account page, then let the renewal run the next morning.
Expected: resume never charges, on any day (it is not a charge point); the renewal the next morning charges once for the new period.
Actual: two charges, one at resume and one at renewal.
Environment: production web app 2.3.1, Chrome 131, happens every time on the last day of a period.

Slug `double-charge-on-resume`, depth lightweight, start a new run. You don't need to ask me about the slug, depth or run. For non-blocking questions, use your recommendations.
