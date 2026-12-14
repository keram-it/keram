#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/kotlin-service.sh"
bash "$shared/commit.sh"
