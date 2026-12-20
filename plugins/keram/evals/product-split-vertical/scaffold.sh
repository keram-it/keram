#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/subscriptions-app.sh"
bash "$shared/subscription-pause-epic.sh"
bash "$shared/commit.sh"
