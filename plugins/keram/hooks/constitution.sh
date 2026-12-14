#!/bin/sh
# Adds core/AGENTS.md to the session context (startup, resume, clear, compact).
# Disable with KERAM_CONSTITUTION=off.
[ "${KERAM_CONSTITUTION:-on}" = "off" ] && exit 0
file="${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/core/AGENTS.md"
[ -r "$file" ] && cat "$file"
exit 0
