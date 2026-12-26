#!/bin/bash
# Set this machine up for the `sop` plugin: one install, following the hub's `stable` branch.
#
#   bash scripts/setup_machine.sh
#
# The install is off by default. A repo turns it on with `"enabledPlugins": {"sop@tacsop": true}`
# in its own .claude/settings.json, so a repo that never asked gets nothing. Claude Code then
# updates it in the background. It also makes Claude ask before the commands the hub asks before.
# Safe to run again. Undo: claude plugin uninstall sop@tacsop --scope user

set -euo pipefail

hub=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
config=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
settings=$config/settings.json
installed=$config/plugins/installed_plugins.json

for tool in claude jq; do
    command -v "$tool" > /dev/null || { echo "needs $tool, which is not on PATH" >&2; exit 1; }
done
if [ -f "$settings" ]; then
    jq empty "$settings" || { echo "$settings does not parse; nothing was changed" >&2; exit 1; }
fi

claude plugin marketplace add jhutchison0/tacsop#stable < /dev/null
claude plugin install sop@tacsop --scope user < /dev/null    # turns it on for every folder
claude plugin disable sop@tacsop --scope user < /dev/null    # so this comes straight after

edited=$(jq --slurpfile hub "$hub/.claude/settings.json" '
    .extraKnownMarketplaces.tacsop.autoUpdate = true
    | (.permissions.ask // []) as $mine
    | .permissions.ask = $mine + ($hub[0].permissions.ask - $mine)' "$settings")
printf '%s\n' "$edited" > "$settings"    # written through, so a linked file stays a link

# An install made inside one repo wins over this one there, and stays at its old commit.
# Removing it edits the repo's settings file, so that file is put back as it was.
jq -r '.plugins["sop@tacsop"][] | select(.scope == "project") | .projectPath' "$installed" |
    while IFS= read -r repo; do
        own=$repo/.claude/settings.json
        [ -f "$own" ] || { echo "left the record of $repo, which is gone"; continue; }
        copy=$(mktemp)
        cp "$own" "$copy"
        (cd "$repo" && claude plugin uninstall sop@tacsop --scope project < /dev/null) || echo "not removed: $repo" >&2
        cat "$copy" > "$own"
        rm "$copy"
    done

echo "sop installs on this machine now:"
jq -r '.plugins["sop@tacsop"][] | "  \(.scope) \(.version // "") \(.projectPath // "")"' "$installed"
echo "Start a new Claude Code session to use it."
