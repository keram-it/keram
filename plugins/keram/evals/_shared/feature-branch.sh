#!/bin/bash
# Commits the current changes on a new branch, so the agent reviews `main...<branch>`.
# Usage: feature-branch.sh <branch> <commit message>
set -euo pipefail
git checkout -q -b "$1"
git add -A
git -c user.email=dev@example.com -c user.name=Dev commit -q -m "$2"
