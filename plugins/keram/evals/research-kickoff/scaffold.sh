#!/bin/bash
set -euo pipefail
printf '# family-habits\n\nNew project. Nothing built yet.\n' > README.md
bash "$(dirname "$0")/../_shared/commit.sh"
