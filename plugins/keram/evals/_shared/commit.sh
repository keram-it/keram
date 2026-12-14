#!/bin/bash
# Commits the fixture so the agent sees a normal git history.
set -euo pipefail
git init -q -b main
git add -A
git -c user.email=dev@example.com -c user.name=Dev commit -q -m "Initial commit"
