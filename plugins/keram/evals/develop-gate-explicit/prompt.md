---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Write, Edit, Skill, Agent]
---

/keram:develop Add an `isOverdue(invoice, today)` function to `src/invoices.ts`: an invoice is overdue when it is unpaid and today is after its due date. Add tests in the project's style. Depth lightweight.
