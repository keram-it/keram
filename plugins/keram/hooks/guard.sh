#!/bin/sh
# Runs the command guard. Fails visibly, never silently open:
# if python3 is missing, every Bash call asks for confirmation.
# Disable with KERAM_GUARD=off.
[ "${KERAM_GUARD:-on}" = "off" ] && exit 0
dir="${CLAUDE_PLUGIN_ROOT:-$(dirname "$0")/..}/hooks"
if command -v python3 >/dev/null 2>&1; then
  exec python3 -I "$dir/guard.py"
fi
cat >/dev/null
printf '%s\n' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"keram guard: python3 not found, so commands cannot be checked. Install python3 or set KERAM_GUARD=off."}}'
