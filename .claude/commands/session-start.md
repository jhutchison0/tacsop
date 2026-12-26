---
description: "Load the project context, check health, and review tasks at the start of a session"
---

# Session Start - Load Context

Load project context and prepare for a new development session.

**Project notes**: if `.claude/project/session-start.md` exists, read it before you start. It adds to what follows, and where the two differ it wins.

## Step 1: Read Project Configuration

Read `config/project.yaml` - the central source of truth containing:
- Current phase and version
- Design pillars
- Build phases with status tracking
- Directory structure
- The machine roster (`machines:`), read in Step 1.5

Where the repo has none, say so in one line and go on.

## Step 1.5: Identify the Machine

```bash
# The repo's own machine module, wherever it keeps one, run from this checkout's code.
m=$(git grep -lE 'gethostname|platform\.node' -- ':(glob)src/**/machine.py' | head -1)
py=.venv/bin/python; [ -x "$py" ] || py=.venv/Scripts/python.exe
if [ -z "$m" ]; then echo "$(hostname) (no machine module under src/)"
elif [ ! -x "$py" ]; then echo "$(hostname) (no venv here, so $m did not run)"
else PYTHONPATH=src "$py" -m "$(echo "$m" | sed 's|^src/||; s|\.py$||; s|/|.|g')"; fi
```

Prints one line, for example `titanx (workstation, work+personal)`. Report it.

This runs before Step 4 because Step 4 is the first step whose behavior depends
on where you are: which remotes reach, whether a git identity is set, which
reference repos exist on disk.

If it prints a reason in brackets instead of a role, report the line and go on; the project notes may name the command. If the output says the host is not in the roster, say so and offer to add it to
`config/project.yaml` under `machines:`. Do not add it silently. An unlisted box
still works; it just knows less.

## Step 2: Check Current Phase

Read `config/project.yaml` build_phases section:
- Find the current active phase (status: "in_progress")
- Understand what's being built
- What's the deliverable for this phase?
- What phases are completed vs pending?

## Step 3: Load Recent Session

Find the newest session doc by name, `ls docs/sessions/*.md | sort | tail -1`, and read it to understand what was done last session. Names are date-first; modification times are not, and a fresh clone gives every file the same one. When that date has two docs, read both.

## Step 3.5: Check Task List

Read `docs/tasks.md` and report the following. Where the repo has none, say so in one line and go on.
- The `## Focus` section at its head: the campaign's order, as intent
- Active tasks (count and list)
- Blocked tasks (count and reasons)
- Any stale tasks (no update in 3+ sessions)
- Suggest which active tasks align with today's work

Where the repo keeps `docs/tasks-parked.md` (open P3 items) and `docs/tasks-completed.md`, do not read them here. Count the parked items with `grep -c '^- \[ \]' docs/tasks-parked.md`.

## Step 3.6: Check What This Repo Owes

A plugin update brings every shared file up to date by itself. This prints the few things only this repo can change, one `OWED` line each, and nothing when it owes nothing.

```bash
owed="${CLAUDE_PLUGIN_ROOT}/scripts/owed.sh"
if [ -f "$owed" ]; then echo "sop plugin: $(basename "${CLAUDE_PLUGIN_ROOT}")"; bash "$owed"; fi
```

The first line names the plugin's commit, which is the release this session runs. Report each `OWED` line. Do not act on one without the user's word. A line this repo has decided against goes in `.claude/project/declined`, by its name.

## Step 3.7: Read the Gap Register

Read `docs/gaps.md` and report each open gap with the decision it blocks. Where the repo has none, say so in one line and go on. A gap is
something nobody can see yet; if today's work rests on one of them, say so before
starting.

## Step 4: Verify Health

For the tests, run the test command this repo's `CLAUDE.md` names. Only if it names none, run `.venv/bin/pytest`: a whole suite can drive hardware or reach a live service.

```bash
# Sync with the remote first. A diverged branch stops here, for the user.
if git rev-parse -q --verify '@{u}' >/dev/null 2>&1; then git fetch && git pull --ff-only; else echo "no upstream: nothing to sync"; fi
.venv/bin/pytest      # or the command CLAUDE.md names (Windows: .venv\Scripts\pytest)
git status            # Check for uncommitted changes
git branch -v         # Current branch state
```

Then check the tools the session will need. Each check prints one line when
something is wrong and nothing when it is fine, so a gap surfaces in the first
minute instead of at session end:

```bash
if ! { git config user.name && git config user.email; } >/dev/null; then
  echo "NO GIT IDENTITY: commits fail (/session-end Step 3)"
fi
if [ -d "${VIRTUAL_ENV:-}" ] && [ "$(CDPATH= cd "$VIRTUAL_ENV" && pwd -P)" != "$(CDPATH= cd .venv 2>/dev/null && pwd -P)" ]; then
  echo "STRAY VIRTUAL_ENV=$VIRTUAL_ENV: an install without --python lands there, not in .venv (every uv pip command)"
fi
for cli in gh glab; do
  if command -v "$cli" >/dev/null && ! "$cli" auth status >/dev/null 2>&1; then
    echo "$cli AUTH CHECK FAILED (not logged in, or offline): merge and CI results are UNVERIFIED (/session-end Step 6)"
  fi
done
```

A stray `VIRTUAL_ENV` came from the shell that launched this session. Pin
`--python .venv` on every `uv pip` command. `unset VIRTUAL_ENV` lasts one shell,
and in Claude Code each Bash call is a new shell; to clear it, exit, run
`deactivate` in the launching shell, and relaunch. A failed `gh` or `glab` auth
check means a merge or CI result cannot be verified from here: report it as
`UNVERIFIED: <blocker>`, never as passing.

## Step 5: Summarize and Ready

Provide a brief summary. Each line ends with a tag saying where it came from, so a
reader can tell what was measured this turn from what a document held when it was
written:

- `[measured: <command>]`: run this turn; true now.
- `[identity: config/project.yaml]`: slow-moving; changes only when someone edits it.
- `[record: <file>, <date>]`: history; true as of that date, not now.
- `[intent: <file>]`: what is planned; not a state.
- `[register: <file>]`: maintained estimates and gaps.
- `[unchecked: <reason>]`: could not be measured this turn; give the reason and no value.

Never restate a count or a status from a record or the task list as if it were
current. If a decision today rests on it, run the command that measures it (Picture
Style rule 6) and report that instead.

1. **Machine**: Which box this is, from Step 1.5 `[measured: Step 1.5's command]`
2. **Version**: Current version `[identity: config/project.yaml]`
3. **Phase**: Current build phase and its deliverable `[identity: config/project.yaml]`
4. **Recent Work**: Last session summary `[record: <newest docs/sessions/ file by name>, <its date>]`
5. **Focus**: The campaign's next steps, in order `[intent: docs/tasks.md]`
6. **Tasks**: Active and blocked counts as the list stands, and the top priority items `[intent: docs/tasks.md]`
7. **Gaps**: Open gaps and the decision each blocks, from Step 3.7 `[register: docs/gaps.md]`
8. **Pending**: Key items remaining in current phase `[intent: docs/tasks.md]`
9. **Test Status**: All passing or failures? `[measured: .venv/bin/pytest]`
10. **Git State**: Branch, uncommitted changes? `[measured: git status, git branch -v]`
11. **Tools**: each line Step 4's tool checks printed, or "all present" if they printed nothing `[measured: Step 4's tool checks]`

Then ask: **"What would you like to work on today?"**

---

## Quick Reference

These docs exist for deeper dives - reference them when relevant:

| Topic | Location |
|-------|----------|
| Design philosophy | `docs/design/pillars.md` |
| Project roadmap | `docs/design/roadmap.md` |
| Phase tracking | `config/project.yaml` -> `build_phases:` section |
