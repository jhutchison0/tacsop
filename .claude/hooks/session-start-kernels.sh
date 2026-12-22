#!/bin/bash
# SessionStart and SubagentStart, for a repo that takes the `sop` plugin.
#
# Sends the four house-style kernels, which a plugin cannot deliver as CLAUDE.md.
# The hub's own CLAUDE.md is the one source: this prints four of its sections.
# The hub does not register this hook, because it loads that file already.
#
# Invariant: this script exits 0 on every path. Without jq it says so, because the
# audit hook needs jq too and is silent without it.
set -uo pipefail

source_file="${CLAUDE_PLUGIN_ROOT:-}/CLAUDE.md"
[ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -f "$source_file" ] || exit 0
if ! command -v jq >/dev/null 2>&1; then
    echo '{"systemMessage": "sop plugin: jq is not installed, so the house style and the test-first audit are off."}'
    exit 0
fi

event=$(jq -r '.hook_event_name // empty' 2>/dev/null)
case "$event" in
    SessionStart | SubagentStart) ;;
    *) exit 0 ;;
esac

kernels=$(awk '/^## /{keep = ($0 ~ /^## (Prose|Figure|Claim|Picture) Style$/)} keep' "$source_file")
[ -n "$kernels" ] || exit 0

jq -n -c --arg event "$event" --arg text "$kernels" \
    '{hookSpecificOutput: {hookEventName: $event, additionalContext: $text}}' 2>/dev/null
exit 0
