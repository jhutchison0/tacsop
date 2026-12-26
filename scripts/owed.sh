#!/bin/bash
# What a repo on the `sop` plugin still owes by hand. Run it anywhere in the repo.
#
# A plugin update changes every shared command, agent, skill and hook by itself.
# This prints the rest: the few things that live in the repo, where only a person
# or a script run there can change them. Each check reads the repo, so a finished
# one goes quiet by itself. `/sop:session-start` runs this from the plugin's copy.
#
# To add one: a line here, and a repo that owes it in tests/unit/test_owed.py.
# To refuse one: put its name on a line in the repo's .claude/project/declined.
# It only reads, and exits 0 always.

sop=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
top=$(git rev-parse --show-toplevel 2>/dev/null) && cd "$top" || exit 0

owe() { # owe <check> <what to do> <what was found; empty when nothing is owed>
    [ -n "$3" ] || return 0
    grep -qsxF -- "$1" .claude/project/declined && return 0
    printf 'OWED %s: %s (%s)\n' "$1" "$2" "$(printf '%s' "$3" | tr '\n' ' ' | cut -c1-120 | sed 's/ *$//')"
}
# Names as they are, not quoted, and only files that are still there.
tracked() { git -c core.quotePath=false ls-files -- "$@" 2>/dev/null | while read -r file; do [ -e "$file" ] && echo "$file"; done; }

# The plugin's own list says which copies would shadow it.
copies=$(sed -n 's|^ *"\./\(\.claude/[^"]*\)",\{0,1\}$|\1|p' "$sop/.claude-plugin/marketplace.json" |
    while read -r path; do [ -e "$path" ] && echo "$path"; done
    ls .claude/hooks/post-tool-shift-left-audit.sh 2>/dev/null)
owe copies "delete these, the plugin supplies them; the hub's scripts/migrate_to_plugin.py does it" "$copies"
owe notice "delete it; the plugin replaced these notices" "$(ls .claude/upstream-update.md 2>/dev/null)"
owe kernels "delete these sections, the plugin sends them; keep this repo's own lines under another heading" \
    "$(grep -E '^## (Prose|Figure|Claim|Picture) Style' CLAUDE.md 2>/dev/null)"

owe settings "track it in git, or no other clone turns the plugin on" \
    "$([ -n "$(tracked .claude/settings.json)" ] || echo .claude/settings.json)"
owe marketplace "delete the tacsop entry under extraKnownMarketplaces; it outranks this machine's own and stops the plugin's automatic update" \
    "$(jq -c '.extraKnownMarketplaces.tacsop.source // empty' .claude/settings.json 2>/dev/null)"
owe install "run the hub's scripts/setup_machine.sh, https://github.com/jhutchison0/tacsop#set-up-a-machine; this copy hides the machine's own and never updates" \
    "$(jq -r --arg here "$top" '.plugins["sop@tacsop"][]? | select(.scope != "user" and (.projectPath // "" | gsub("\\\\"; "/")) == $here) | .version // "installed here"' \
        "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/installed_plugins.json" 2>/dev/null)"
owe ignore "add these to .gitignore; Claude Code and the audit hook write there" \
    "$(git check-ignore -q .claude/settings.json || for path in audits/x agent-memory/x settings.local.json; do
        git check-ignore -q ".claude/$path" || [ -n "$(tracked ".claude/${path%x}")" ] || echo ".claude/${path%x}"; done)"
owe gitattributes "copy the hub's file, then run git add --renormalize ." \
    "$([ -n "$(tracked .gitattributes)" ] || echo .gitattributes)"

owe state "move each line to docs/tasks.md or docs/gaps.md and delete the key" \
    "$(grep -E '^state:|^ +(active_work|known_issues|last_session):' config/project.yaml 2>/dev/null)"
owe formats "delete the copy; the commands read the plugin's" \
    "$({ grep -L '^## Claims' docs/session-doc-format.md; grep -L '| Task | Purpose |' docs/plans/CONOP-FORMAT.md docs/plans/OPORD-FORMAT.md; } 2>/dev/null)"
owe words "add the hub's Cruft Words section; the prose rules cite it" "$(grep -L '^## Cruft Words' LANGUAGE.md 2>/dev/null)"
owe python "raise the minimum to 3.11" "$(grep -E 'requires-python.*3\.([0-9]|10)([^0-9]|$)' pyproject.toml 2>/dev/null)"
owe ci "write uv venv --clear, or a cached runner fails" \
    "$(tracked '.github/workflows/*.yml' '.github/workflows/*.yaml' | while read -r file; do
        grep -q setup-uv "$file" && grep -HE '^[^#]*uv venv' "$file" | grep -v -- --clear; done)"

owe isolation "stop a test from deleting real files: the shift-left-testing skill's ISOLATION.md, Adopting Downstream" \
    "$([ -z "$(tracked 'tests/*.py')" ] || grep -qs 'tests\.isolation' pyproject.toml pytest.ini setup.cfg tox.ini || echo 'tests/ has no tripwire')"
owe notebook-leak "copy the hub's module at cb7617d or later; the old one prints a reader's value" \
    "$(tracked '*test_notebooks.py' | while read -r file; do grep -L withheld "$file"; done)"
owe timezone "catch ZoneInfoNotFoundError and add tzdata for Windows" \
    "$(tracked 'src/*.py' | while read -r file; do grep -qs 'ZoneInfo(' "$file" && grep -L ZoneInfoNotFoundError "$file"; done)"
owe exponential "copy the hub's exponential(); a rate near zero crashes this one" \
    "$(tracked '*value_functions.py' | while read -r file; do grep -qs 'def exponential' "$file" && grep -L 'abs(rate) <' "$file"; done)"
owe lake "refresh it from the hub, or delete it if no code here uses a lake or home storage" \
    "$([ ! -d .claude/skills/lake-conventions ] || diff -rq .claude/skills/lake-conventions "$sop/.claude/skills/lake-conventions" 2>/dev/null | head -1)"
owe audit-paths "start each pattern in .claude/project/audit-paths at the repo's root, as in scripts/*.py; this one matches nothing" \
    "$(cat .claude/project/audit-paths 2>/dev/null | tr -d '\r' | grep -v '^#' | grep -E '^(/|\./|\*/)|[[:space:]]$')"
owe scientist "copy the hub's; this one may write a private report into a public repo" \
    "$(grep -L 'owns the sensitivity' .claude/agents/decision-scientist.md 2>/dev/null)"
exit 0
