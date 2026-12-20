#!/bin/bash
set -euo pipefail
printf '# pomodoro\n\nNew project.\n' > README.md
bash "$(dirname "$0")/../_shared/commit.sh"
