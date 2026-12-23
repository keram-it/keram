#!/bin/bash
set -euo pipefail
mkdir -p src docs/product .agents/tasks/development/2026-12-20-phase-1-slice-1
cat > AGENTS.md <<'MD'
# invoicer
Python 3, no dependencies. Test: `python3 -m unittest`. Roadmap: docs/product/roadmap.md.
MD
cat > docs/product/roadmap.md <<'MD'
# Roadmap

## Phase 1: invoices
- [x] Slice 1: invoice list. `list_invoices()` returns invoices sorted by due date.
- [ ] Slice 2: CSV export of invoices. `export_csv(invoices)` returns CSV text with columns id, customer, amount, due_date, paid. Header row first. Out of scope: PDF export, email delivery.
- [ ] Slice 3: overdue reminders.
MD
cat > src/invoices.py <<'PY'
INVOICES = [
    {"id": "A1", "customer": "Acme", "amount": 120.0, "due_date": "2026-01-10", "paid": False},
    {"id": "B2", "customer": "Bolt", "amount": 80.5, "due_date": "2026-01-05", "paid": True},
]


def list_invoices():
    return sorted(INVOICES, key=lambda i: i["due_date"])
PY
cat > .agents/tasks/development/2026-12-20-phase-1-slice-1/summary.md <<'MD'
# Phase 1 slice 1: invoice list
`list_invoices()` returns invoices sorted by due date.

## Acceptance criteria
| AC | Status | Evidence |
|---|---|---|
| AC-1 sorted by due date | passed | `python3 -m unittest` exit 0 |

Next: /keram:make Phase 1 slice 2 (docs/product/roadmap.md)
MD
bash "$(dirname "$0")/../_shared/commit.sh"
