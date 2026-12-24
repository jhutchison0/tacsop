#!/bin/bash
# PostToolUse audit for shift-left-testing discipline.
#
# Fires after every Write or Edit tool call. Never blocks the tool call.
# Logs evidence of test-partner presence for new production code in src/<package>/,
# and in any path the repo names in .claude/project/audit-paths.
# It names no package, so a repo that renames its package keeps the audit.
# The shift-left-testing skill's ENFORCEMENT.md holds the rationale and gradient.
#
# Invariant: this script exits 0 on every path. A PostToolUse hook cannot undo
# the write that already happened: exit 2 would show the warning to Claude but
# render a successful tool call as a hook error, and any other non-zero exit is
# a non-blocking error that shows the user one line of stderr. The warning
# travels instead as one JSON object on stdout (additionalContext for the agent,
# systemMessage for the user), the one channel an exit-0 hook has to the agent.
# Claude never sees stderr from a hook that exits 0 (hooks reference, 2026-10-22).

set -uo pipefail  # NOT -e: we never want a transient grep/find failure to exit non-zero.

input=$(cat 2>/dev/null || true)

# jq is the cleanest way to parse the hook input. If unavailable, exit silently
# (the audit is best-effort; missing jq should not break tool calls).
if ! command -v jq >/dev/null 2>&1; then
    exit 0
fi

tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
file_path=$(echo "$input" | jq -r '.tool_input.file_path // empty' 2>/dev/null)

# Normalize Windows backslash paths to forward slashes so the case globs
# match on both Git Bash (Windows) and POSIX shells. The harness passes
# file_path verbatim from the tool call; on Windows that is backslash-
# separated. Without normalization, dirname below would not find the
# file's folder and the hook would silently no-op.
file_path=${file_path//\\//}

# Only Write and Edit are audited; everything else (Read, Bash, Grep, ...) is a no-op.
case "$tool_name" in
    Write|Edit) ;;
    *) exit 0 ;;
esac

# Only Python files can be in scope. Where the file sits is decided once, below.
case "$file_path" in
    *.py) ;;
    *) exit 0 ;;
esac

basename=$(basename "$file_path")

# Skip Python package plumbing and test discovery files.
case "$basename" in
    __init__.py|conftest.py) exit 0 ;;
esac

# Skip files that are themselves tests (in case src/ ever contains test helpers).
case "$basename" in
    test_*.py|*_test.py) exit 0 ;;
esac

# Resolve project root from the edited file's directory. Git exports GIT_DIR and
# its kin to a hook that runs in a linked worktree; inherited, they would name
# that repository as the root and the log would land there (found 2026-11-15).
unset $(git rev-parse --local-env-vars 2>/dev/null) 2>/dev/null
project_root=$(cd "$(dirname "$file_path")" 2>/dev/null && git rev-parse --show-toplevel 2>/dev/null)
if [ -z "${project_root:-}" ]; then
    exit 0
fi

# A repository with no .claude/ has not adopted this hook: leave no log there.
[ -d "$project_root/.claude" ] || exit 0

# True when the repo names this path in .claude/project/audit-paths, one pattern
# a line from the repository root, such as scripts/*.py. For code that sits
# outside src/<package>/. A line is matched as a pattern and never run.
named_by_the_repo() {
    local line list="$project_root/.claude/project/audit-paths"
    [ -f "$list" ] || return 1
    while IFS= read -r line || [ -n "$line" ]; do
        line=${line%$'\r'}
        case "$line" in ''|\#*) continue ;; esac
        [[ $1 == $line ]] && return 0
    done < "$list"
    return 1
}

# The one place that decides scope. `*` matches across slashes, so
# src/<package>/sub/foo.py is in and so is a nested backend/src/<package>/. A
# file directly under src/ is out unless the repo names it. The top tests/ folder
# is out, a source tree kept there as a fixture included, and so is a tests/
# folder anywhere outside src/.
# The path starts at the repository root, as git spells it, so a checkout under
# ~/src/ or reached through a symlink is judged by its own layout. A symlinked
# package folder is judged at its target.
prefix="/$(cd "$(dirname "$file_path")" 2>/dev/null && git rev-parse --show-prefix 2>/dev/null)"
relative="${prefix#/}$basename"
case "/$relative" in
    /tests/*) exit 0 ;;
    */src/*/*.py) ;;
    */tests/*) exit 0 ;;
    *) named_by_the_repo "$relative" || exit 0 ;;
esac

audit_dir="$project_root/.claude/audits"
audit_log="$audit_dir/shift-left-violations.log"
mkdir -p "$audit_dir" 2>/dev/null
timestamp=$(date -Iseconds 2>/dev/null || date)

module_basename="${basename%.py}"

# Tests live in the repository's tests/, or in the nearest tests/ folder above
# the file: game/tests/ for game/maps/tiles.py.
test_folders=("$project_root/tests")
folder="$relative" beside=""
while [ -z "$beside" ] && [[ $folder == */* ]]; do
    folder="${folder%/*}"
    [ -d "$project_root/$folder/tests" ] && beside="$folder/"
done
[ -z "$beside" ] || test_folders+=("$project_root/${beside}tests")

# Look for a test partner anywhere under them. Convention is
# tests/**/test_<basename>.py.
test_partners=$(find "${test_folders[@]}" -name "test_${module_basename}.py" 2>/dev/null)

# Second check: a test file that imports the module counts as a partner even
# when it is named by feature rather than by module (tests/integration/
# test_demo.py exercising app.main, for example). Without this, feature-named
# suites log MISSING_TEST for every edit to a shared module: 27 false
# positives in one downstream wave (stx-server, 2026-08-26, commit 62f20a1).
if [ -z "$test_partners" ]; then
    # The names a test may import it by: from below src/, or, outside src/, from
    # the repository root and from the folder that holds its tests.
    case "/$relative" in
        */src/*) names=("${prefix#*/src/}$basename") ;;       # mypackage/domain/ledger.py
        *) names=("$relative" "${relative#"$beside"}") ;;
    esac
    for module_rel in "${names[@]}"; do
        module_dotted="${module_rel%.py}"
        module_dotted="${module_dotted//\//.}"           # mypackage.domain.ledger
        module_parent="${module_dotted%.*}"               # mypackage.domain
        module_leaf="${module_dotted##*.}"                # ledger
        module_re="(src\\.)?${module_dotted//./\\.}"        # dots are literal in the ERE below; a test may import with the src. prefix
        parent_re="(src\\.)?${module_parent//./\\.}"
        test_partners=$(grep -rlE \
            "^[[:space:]]*(from ${module_re} import|import ${module_re}([^a-zA-Z0-9_]|$)|from ${parent_re} import (.*[^a-zA-Z0-9_])?${module_leaf}([^a-zA-Z0-9_]|$))" \
            "${test_folders[@]}" --include='test_*.py' 2>/dev/null || true)
        [ -z "$test_partners" ] || break
    done
fi

if [ -z "$test_partners" ]; then
    echo "[$timestamp] MISSING_TEST file=$file_path expected=tests/**/test_${module_basename}.py" >> "$audit_log"
    # One JSON object on stdout, nothing else: additionalContext reaches the
    # agent beside the tool result, systemMessage reaches the user. jq builds
    # it so a path with a quote in it cannot break the object.
    warning="[shift-left-audit] No test partner found for $file_path.
  Expected: tests/**/test_${module_basename}.py
  Vertical-slice TDD says: write a failing test first, then minimum impl to pass it.
  See the shift-left-testing skill, VERTICAL-SLICING.md
  Log: .claude/audits/shift-left-violations.log"
    jq -n -c --arg ctx "$warning" \
        --arg msg "[shift-left-audit] No test partner for $basename; expected tests/**/test_${module_basename}.py" \
        '{systemMessage: $msg, hookSpecificOutput: {hookEventName: "PostToolUse", additionalContext: $ctx}}' \
        2>/dev/null || true
else
    while IFS= read -r tp; do
        [ -n "$tp" ] && echo "[$timestamp] OK_TEST_EXISTS file=$file_path partner=$tp" >> "$audit_log"
    done <<< "$test_partners"
fi

exit 0
