#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/inventory-cli.sh"
bash "$shared/commit.sh"
