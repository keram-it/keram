#!/bin/bash
set -euo pipefail
shared="$(dirname "$0")/../_shared"
bash "$shared/subscriptions-app.sh"
# The places the brief names, so the run can find them instead of asking.
mkdir -p scripts .github/workflows docs/adr
cat > scripts/sync_billing.sh <<'SH'
#!/bin/bash
# Copies billing settings into the web app before a deploy.
cp src/subscriptions/billing.py build/billing.py
SH
cat > .github/workflows/ci.yml <<'YML'
name: ci
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -m pytest -q --cov=src/subscriptions
      - run: bash scripts/sync_billing.sh
YML
cat > docs/adr/0003-module-layout.md <<'MD'
# ADR-3: module layout
All subscription code, billing included, lives in src/subscriptions.
MD
bash "$shared/commit.sh"
