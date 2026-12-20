---
name: help
description: List Keram's commands with a one-line summary each, or one command in detail (what it does, arguments, outputs, limits, example). Invoked as /keram:help or /keram:help --detail <name>.
disable-model-invocation: true
argument-hint: "[--detail [name]]"
---

# help

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/keram-help" $ARGUMENTS` and show its output to the user as it is, without summarising or reordering it. It's generated from the skills themselves, so it's current.

If the user named a command without `--detail` (for example `/keram:help develop`), run it with `--detail develop`. If the script reports an unknown name, show the list of known ones.
