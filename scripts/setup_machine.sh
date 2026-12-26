#!/bin/bash
# Set this machine up for the `sop` plugin: one install, following the hub's `stable` branch.
#
#   bash scripts/setup_machine.sh
#
# The install is off by default. A repo turns it on with `"enabledPlugins": {"sop@tacsop": true}`
# in its own .claude/settings.json, so a repo that never asked gets nothing. Claude Code then
# updates it in the background. The script also makes Claude ask before the commands the hub asks
# before, in every repo. Safe to run again. It keeps your settings as they were before the first
# run in settings.json.before-sop. README.md, "Set Up a Machine", says how to undo it.

set -euo pipefail

hub=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
config=${CLAUDE_CONFIG_DIR:-$HOME/.claude}
settings=$config/settings.json
installed=$config/plugins/installed_plugins.json

stop() { echo "$*" >&2; exit 1; }
edit_settings() { # edit_settings <jq arguments>: written through, so a linked file stays a link
    local edited
    edited=$(jq "$@" "$settings")
    printf '%s\n' "$edited" > "$settings"
}

for tool in claude jq; do
    command -v "$tool" > /dev/null || stop "needs $tool, which is not on PATH"
done
if [ -s "$settings" ]; then
    jq empty "$settings" || stop "$settings does not parse; nothing was changed"
    [ -e "$settings.before-sop" ] || cp -p "$settings" "$settings.before-sop"
    # An entry added by hand with no branch would refuse the next command.
    edit_settings 'if .extraKnownMarketplaces.tacsop.source then .extraKnownMarketplaces.tacsop.source.ref = "stable" else . end'
fi

claude plugin marketplace add jhutchison0/tacsop#stable < /dev/null
claude plugin install sop@tacsop --scope user < /dev/null    # turns it on in every folder, so:
claude plugin disable sop@tacsop --scope user < /dev/null ||
    stop "sop is on in every folder now; run: claude plugin disable sop@tacsop --scope user"

edit_settings --slurpfile hub "$hub/.claude/settings.json" '
    .extraKnownMarketplaces.tacsop.autoUpdate = true
    | (.permissions.ask // []) as $mine
    | .permissions.ask = $mine + ($hub[0].permissions.ask - $mine)'

# An install made inside one repo wins over this one there, and stays at its old commit.
# Removing it edits that repo's settings file, so the file is put back as it was.
left=
while IFS=' ' read -r scope repo; do
    [ -d "$repo" ] || { echo "left the record of $repo, which is gone"; continue; }
    own=$repo/.claude/settings.json
    [ "$scope" = project ] || own=$repo/.claude/settings.local.json
    copy=$(mktemp)
    if [ -f "$own" ]; then cp "$own" "$copy"; fi
    (cd "$repo" && claude plugin uninstall sop@tacsop --scope "$scope" < /dev/null) || left="$left $repo"
    if [ -s "$copy" ]; then cat "$copy" > "$own"; fi
    rm "$copy"
done < <(jq -r '.plugins["sop@tacsop"][] | select(.scope == "project" or .scope == "local") | "\(.scope) \(.projectPath)"' "$installed" | tr -d '\r')
[ -z "$left" ] || stop "an old install is left, and it wins in its repo:$left"

echo "sop installs on this machine now:"
jq -r '.plugins["sop@tacsop"][] | "  \(.scope) \(.version // "") \(.projectPath // "")"' "$installed"
echo "Start a new Claude Code session to use it."
