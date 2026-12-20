#!/bin/bash
# Base fixture for product-workflow cases: a tiny offline Python subscriptions service with a
# feature spec that leaves two pause decisions open (duration limit, billing treatment).
set -euo pipefail
mkdir -p src/subscriptions tests docs/features

cat > README.md <<'EOF'
# subscriptions-service

Manages customer subscriptions for the web shop: plans, renewals, billing periods and invoices.
The web app's account page calls this service. One team (web team) owns this service and the web app.

Run tests: `python3 -m pytest -q`
EOF

cat > docs/features/subscriptions.md <<'EOF'
# Subscriptions: feature spec

Status: current (2026-11)

## Today
- A customer has one active subscription with a monthly billing period.
- Renewal charges the saved card on the first day of each period and issues an invoice.
- Customers can cancel from the account page; cancellation takes effect at the end of the period.
- Customers with an overdue invoice see a banner and can't change plans until it's paid.

## Roles
- Customer: manages their own subscription on the account page.
- Support agent: can view any subscription and issue refunds in the admin tool.

## Open product questions
- Pause: customers have asked to pause instead of cancelling. Not decided: whether there is a
  maximum pause length, and how billing works for a period that is partly paused (charge in full,
  prorate, or skip). Product owns both decisions.
EOF

cat > docs/features/billing.md <<'EOF'
# Billing

Status: current (2026-11)

- Exactly one charge per billing period. A second charge in the same period is a defect.
- Charges happen at renewal (period start) and on plan upgrade (prorated).
- Refunds are issued by support agents only.
EOF

cat > src/subscriptions/__init__.py <<'EOF'
EOF

cat > src/subscriptions/models.py <<'EOF'
from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Status(Enum):
    ACTIVE = "active"
    CANCELLING = "cancelling"
    CANCELLED = "cancelled"


@dataclass
class Subscription:
    id: str
    customer_id: str
    plan: str
    status: Status
    period_start: date
    period_end: date
    overdue_invoice: bool = False
    charges: list = field(default_factory=list)
EOF

cat > src/subscriptions/billing.py <<'EOF'
from datetime import date

from .models import Subscription


def renew(sub: Subscription, today: date) -> None:
    """Charge the saved card at the start of a new period."""
    if today >= sub.period_end:
        sub.charges.append(("renewal", today))
        sub.period_start = sub.period_end
        sub.period_end = date(sub.period_end.year + (sub.period_end.month // 12),
                              sub.period_end.month % 12 + 1, sub.period_end.day)
EOF

cat > src/subscriptions/api.py <<'EOF'
from .models import Status, Subscription


def cancel(sub: Subscription) -> Subscription:
    """Cancellation takes effect at the end of the current period."""
    if sub.status is Status.ACTIVE:
        sub.status = Status.CANCELLING
    return sub
EOF

cat > tests/test_billing.py <<'EOF'
from datetime import date

from src.subscriptions.billing import renew
from src.subscriptions.models import Status, Subscription


def test_renew_charges_once_per_period():
    sub = Subscription("s1", "c1", "basic", Status.ACTIVE, date(2026, 11, 1), date(2026, 12, 1))
    renew(sub, date(2026, 12, 1))
    renew(sub, date(2026, 12, 2))
    assert len(sub.charges) == 1
EOF

cat > .gitignore <<'EOF'
__pycache__/
.agents/tasks/
EOF
