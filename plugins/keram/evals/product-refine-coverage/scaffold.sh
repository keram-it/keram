#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/subscriptions-app.sh"
bash "$shared/subscription-pause-epic.sh"
s=.agents/product/stories/subscription-pause
mkdir -p "$s"
story() { cat > "$s/$1"; }
story 01-pause-from-account-page.md <<'EOF'
---
title: Pause a subscription from the account page
type: story
status: approved
epic: subscription-pause
updated: 2026-12-19
---

# Pause a subscription from the account page

As a **customer**, I want **to pause my subscription for 1–3 months** so that **I stop paying while I'm away**.

## Acceptance criteria
- **AC-1** (epic AC-1): The account page offers Pause with a choice of 1, 2 or 3 months for an active subscription.
- **AC-2** (epic AC-2): Once the pause has started, the account page shows a "Paused" badge with the resume date; before that it shows the pause as scheduled with its start date.
EOF
story 02-resume-early.md <<'EOF'
---
title: Resume a paused subscription early
type: story
status: approved
epic: subscription-pause
updated: 2026-12-19
---

# Resume a paused subscription early

## Acceptance criteria
- **AC-1** (epic AC-3): A paused customer can choose Resume now; the subscription becomes active immediately.
- **AC-2** (epic AC-3): Resuming early charges once on the resume date, and the renewal day moves to the resume date.
EOF
story 03-skip-paused-renewals.md <<'EOF'
---
title: Skip renewal charges for paused periods
type: story
status: approved
epic: subscription-pause
updated: 2026-12-19
---

# Skip renewal charges for paused periods

## Acceptance criteria
- **AC-1** (epic AC-4): No renewal charge is made for a billing period that is entirely paused.
- **AC-2**: Admins can export a CSV of all paused subscriptions with their resume dates.
EOF
story 04-pause-confirmation-email.md <<'EOF'
---
title: Send a confirmation email when a pause starts
type: story
status: approved
epic: subscription-pause
updated: 2026-12-19
---

# Send a confirmation email when a pause starts

## Acceptance criteria
- **AC-1** (epic AC-6): When a pause is scheduled, the customer receives an email stating the start and resume dates.
- **AC-2** (epic AC-2): Once the pause has started, the account page shows a "Paused" badge with the resume date.
EOF
bash "$shared/commit.sh"
