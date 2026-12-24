# Review: The Fleet Migration Order, Read as an Adversary

**Author**: code-reviewer
**Date**: 2026-12-23
**Type**: Config review
**Reviewed**: `docs/plans/opord_armory_fleet_migration.md`, against `32fd6dc` at the start and `15bdf39` on `topic/armory-fleet` at the end. The branch moved while I worked; line numbers are from `15bdf39`.
**Read beside**: [the outgoing-updates review](20261223_outgoing_updates_review.md) and [the proposer's round](../plans/20261223_fleet_migration_proposal.md). Where they already hold a finding, this report confirms it in one line.

## Verdict

**GO-WITH-FIXES: 3 Critical, 9 Warning, 5 Suggestion.** The plugin mechanics hold. The danger is in what the order runs unattended inside real checkouts, and in an undo that works only until someone edits a task list.

**How it was tested.** Claude Code 2.1.355 with a scratch `CLAUDE_CONFIG_DIR`, a local clone standing in for GitHub, and a local stub in place of the model. No real model was called. "The session is sent X" is therefore observed, and "the model does X" is not. Sibling repos were read with `git` and Python file reads; none of their code ran, and none was written to. Repos are counted, never named.

---

## Critical

### C1. The live check runs every repo's whole test suite, with the network open

Wave 3 gives each repo "one live check", and Wave 2 defines it as `/sop:session-start` reaching Step 5. Step 4 of that command runs `git fetch && git pull --ff-only` and then `.venv/bin/pytest` (`.claude/commands/session-start.md:88-89`). The order's own constraint says "No network from a sibling's tests. No hardware tests."

The same whole-suite command sits in four more shipped files: `pcc.md:42`, `sitrep.md:40`, `test-runner.md:15`, and `python-prototyper.md:41`. `test-runner` also says "use proactively", so an agent can start it unasked.

One consumer keeps 41 hardware markers in its tests. Its own runner adds `-m "not hardware"`; its `pytest.ini` does not. Its old `/session-start` called that runner. The shared one calls bare pytest and selects the hardware tests. The lead's standing note on that repo is stricter still: never run the whole suite. The same notes name two other repos whose tests reach public services.

**Fix, two parts.**

1. For tonight, block it on the command line. Do not rely on a sentence in the prompt:

   ```bash
   claude -p "<the check>" --disallowedTools "Bash(*pytest*)" "Bash(git fetch*)" "Bash(git pull*)" Agent
   ```

   Drop `Agent` only for the one memory check in 2b. The check then reads "reaches Step 5 with the suite reported as `[unchecked: blocked for this run]`".

2. In all five files, replace the bare command with one rule: "Run the test command this repo's `CLAUDE.md` names. Only if it names none, run `.venv/bin/pytest`." Subagents load `CLAUDE.md`, so one line there covers all five. Before the hardware repo is merged, that line must be in its `CLAUDE.md`, with the paths that are safe to run. Repos with no pytest suite get a line saying so.

`Evidence:` Step 4's text sent as a Bash call in a scratch repo with a fake `pytest` → with no flags, the fake suite ran; with the flags, `Permission to use Bash with command git fetch && git pull --ff-only ... has been denied`, and `cd . && .venv/bin/python -m pytest -q has been denied`.
`Evidence:` `git grep -c 'pytest.mark.hardware' -- tests` in that repo → 41 in total; its `addopts` holds no `-m`.

### C2. The merge will be refused in 11 checkouts

In 11 of 23 repos `.claude/doctrine-delivered` is tracked and has uncommitted changes. `scripts/migrate_to_plugin.py` deletes that file on the branch, and M2 as written would edit it. Either way git refuses the merge. An unattended agent that reaches for `git stash` or `git checkout .` to get past the refusal puts other uncommitted work at risk.

The dirty checkout is otherwise harmless: a branch that leaves the mark alone merges cleanly over a modified mark and an untracked notice.

**Fix**: in each checkout, immediately before the merge, and for that one file only:

```bash
cp .claude/doctrine-delivered <ledger folder>/<repo>.mark
git restore .claude/doctrine-delivered
git merge --no-ff topic/sop-plugin
```

Add to the order: "Any other refusal to merge stops that repo. No stash, no `checkout .`, no `reset`."

`Evidence:` the script run in a scratch worktree, then merged into a checkout with a modified mark → `error: Your local changes to the following files would be overwritten by merge: .claude/doctrine-delivered`, exit 2. After the three lines above → exit 0, and the untracked notice is still there.

### C3. The stated undo stops working at the first task edit, and a second merge after it does nothing

Section 4 says `git revert -m 1 <merge>`, then uninstall. Three cases, each run in a throwaway repo:

| Case | Result |
|---|---|
| Undo at once, plugin uninstalled second | Works. Copies back, tree clean |
| Undo after one added parked task, one edited task, one added project note | Exit 1. `docs/tasks.md` conflicts, and git reports `docs/tasks-parked.md` and the note as deleted by the revert. Accepting the deletion loses the new task |
| Undo, fix the branch, merge again | Merges with no error and brings only the fix. The plugin stays off and the copies stay |

The third case is the order's own loop: Wave 2's "no" branch reverts the repo, and the diagram then goes back to Wave 2.

**Fix**: put these in section 4.

```bash
# Undo after the repo has been used: restore the copies, keep the lists and the notes
git diff --quiet HEAD || { echo "uncommitted changes: commit them first"; exit 1; }
if ! git revert -m 1 --no-edit <merge>; then
  git rev-parse -q --verify REVERT_HEAD >/dev/null || exit 1
  git restore --source=HEAD --staged --worktree -- docs .claude/project
  git -c core.editor=true revert --continue
fi
claude plugin uninstall sop@tacsop --scope project    # second, never first

# Try again after an undo: revert the revert, then merge
git revert --no-edit <the revert commit> && git merge --no-ff topic/sop-plugin
```

Keep the first line. Without it, a revert that git refuses falls through to `git restore`, which discards an uncommitted task. I lost one that way in the rehearsal.

Two limits to state beside them. The first recipe assumes the only conflicts are under `docs/` and `.claude/project/`; any other conflict stops it. What an agent learned after the move stays in `sop-<agent>/`, where the restored copy will not look.

`Evidence:` plain undo after use → `CONFLICT (modify/delete): docs/tasks-parked.md deleted in parent of ... and modified in HEAD`, exit 1; with the recipe → exit 0, copies back, the added parked task still there, plugin off; with an uncommitted task → it stops and the task is still there, and the unguarded form lost it. Merge after an undo → `enabledPlugins 0, copied commands 2`; after reverting the revert → `enabledPlugins 1, copied commands 0`. Uninstalling first → the CLI rewrites `settings.json`, and the revert then aborts on local changes.

---

## Warning

**W1. Three repos are behind their remote, and migrating them there builds in a conflict.** They are 5, 12, and 16 commits behind, and the second also has 1 local commit. The missing commits change 15 to 25 workflow files in each. After a local merge the branch has diverged, so `git pull --ff-only` fails at every session start. A merging pull then conflicts on each copy the other machine edited, and on the task list.
*Fix*: before the branch is made, `git merge --ff-only @{u}`. If that fails, leave the repo out and give the reason in the ledger. The 12-and-1 repo will fail.
`Evidence:` rehearsed with a bare remote and two clones → `fatal: Not possible to fast-forward, aborting.`; with a merging pull → `DU .claude/commands/pcc.md`, `UU docs/tasks.md`. Counts are from the fetch of 23:09 tonight.

**W2. The worktrees lack three things and sit in a folder that gets cleaned.** 21 repos have a worktree in the session scratchpad.
- Agent memory is untracked in 11 repos (265 files), so M5's copy does nothing in a worktree, and the script prints nothing about it.
- The unread notice is untracked too, so it is also missed.
- Claude Code does not load `CLAUDE.md` from a session scratchpad, so a live check run there tests the wrong thing.

*Fix*: commit in each worktree before moving on. After the merge, run the script a second time in the real checkout, and list both agent-memory folders to prove the copy. Run live checks only there. Then clean up: `git worktree remove <path> && git branch -d topic/sop-plugin`. The proposer found the second run independently.
`Evidence:` script in a scratch worktree → no memory line; the same script in the merged checkout → `copy .claude/agent-memory/code-reviewer/ to .claude/agent-memory/sop-code-reviewer/`. Debug log → `[CLAUDE.md] not loading ...: it ... is in a session's scratchpad`.

**W3. "Its own suite before and after" runs about 20 unfamiliar suites with nothing around them.** 4 of 23 repos have the isolation tripwire. The order forbids network and names no way to stop it. 4 repos have no venv, so their baseline cannot be measured without a download.
*Fix*: run each suite with outside connections cut off, from the worktree, on the worktree's own code:

```bash
unshare -cn --keep-caps sh -c 'ip link set lo up; PYTHONPATH="$PWD/src:$PWD" exec <checkout>/.venv/bin/python -m pytest <paths>'
```

This does not stop a delete or an overwrite, so read a repo's fixtures for absolute paths before running a suite that has no tripwire. In the hardware repo, name the safe paths. With no venv, write `UNVERIFIED: no venv` in the ledger.
`Evidence:` the wrapper on this machine → `loopback ok, uid 1000`, `outside blocked: [Errno 101] Network is unreachable`.

**W4. The stop rule on `/pcc` check 7 already fires in 2 repos.** Both print lines today, before any change, so both would stop for a reason the migration did not cause.
*Fix*: "stop when check 7 prints a line it did not print before the change". Compare the output in the ledger, never in this repo. For the hub, any line still stops the push.
`Evidence:` check 7's block run read-only in all 23, output cut to counts → 21 silent, 2 with lines; in the hub, silent.

**W5. The order no longer describes what is being built.** The branch deletes the mark that M2 depends on and ships `scripts/owed.sh` in its place. It drops M3's "already sorted" and stops shipping the format copies M6 keeps. A gate cannot compare the build with this text. The parent CONOP is append-only, and its Status Log has no entry for the change to Wave 3, D2, D4, or D7.
*Fix*: rewrite M2, M3, M5, and M6 to match, and add one dated Status Log entry with F1 to F4. While there, fill what `OPORD-FORMAT.md` requires: Wave 3 has no task table, team, or preconditions; Waves 2 and 4 lack a team; Wave 4 lacks an exit criterion; and the stop list lacks "a finding that invalidates a wave's precondition".

**W6. An early repo keeps the old plugin after a later fix.** `claude plugin update` moves one repo at a time. Wave 3 fixes and all of Wave 4 reach the hub after most repos have installed.
*Fix*: a last task after Wave 4's push. In every migrated repo run `claude plugin update sop@tacsop --scope project`, then check that each recorded version equals the hub's `main`.
`Evidence:` update in one scratch repo → that repo at `6acb3c60daa2`, the other two still at `32fd6dcf3c80`.

**W7. `claude plugin list` says "enabled" in a repo where the plugin was never installed.** It prints other repos' records, so it cannot prove an install.
*Fix*: check the recorded path. `jq -r '.plugins["sop@tacsop"][].projectPath' ~/.claude/plugins/installed_plugins.json | grep -xF "$repo"`. (The proposer reports the same.)
`Evidence:` in an uninstalled clone → `Scope: project`, `Status: ✔ enabled`; a session there → `Plugin "sop" is enabled in project settings but isn't installed`, and no kernels sent.

**W8. Another machine is told half of the install.** The message above names only `claude plugin install`. On a machine that has not added the marketplace, that command fails. The clone then has no commands, agents, hooks, or house style.
*Fix*: put both commands from section 4, in order, in each migrated repo's `CLAUDE.md`, and make it a line in Wave 3's list. Add "start Claude at the repo root": a copied `/pcc` works from a subfolder, and `/sop:pcc` does not.
`Evidence:` fresh config folder, trusted clone, install alone → `That marketplace has an entry under extraKnownMarketplaces in your settings, but it hasn't been added`, exit 1. From a subfolder → the copied command's text is sent, the plugin's is not, and no kernels arrive.

**W9. A kept copy runs beside the plugin's.** With both audit hooks registered, one write logs two `MISSING_TEST` lines. With the kernels in `CLAUDE.md` and in the hook, a session gets all four twice, and an edited kernel then sits beside the version it changed. The script already keeps an edited file and exits 1.
*Fix*: make "`migrate_to_plugin.py` exits 0" a condition of the merge, and move the repo's own kernel lines to another heading first. 9 repos have such lines, which confirms the other review's C2.
`Evidence:` one write with both hooks → 2 log lines; kernels in both places → `## Claim Style` appears twice in one request.

---

## Suggestion

**S1. Step 4 prints an error where no upstream is set.** That is 3 of the repos to be migrated, and 1b's Standard says "prints no error". *Fix*: `if git rev-parse -q --verify '@{u}' >/dev/null 2>&1; then git fetch && git pull --ff-only; else echo "no upstream: nothing to sync"; fi`. Tested with and without an upstream.

**S2. Step 1.5 reports a false absence.** `session-start.md:26` looks only under `src/`. Three repos keep the module elsewhere and would read `(no machine module)`. *Fix*: say "none under `src/`", and name the real command in those repos' `.claude/project/session-start.md`.

**S3. Two commands still assume `main`.** `sitrep.md:22` and `pci.md:31` fail with `unknown revision` in the repo whose branch is `master`. In the repo whose working branch is not `main`, they compare against a `main` that is 157 commits behind. *Fix*: reuse the sentence `session-end.md:85` now has, and name the branch in those two repos' notes. Also record in the ledger the 2 repos where F2's merge lands on a feature branch: their `main` keeps the copies until that branch lands.

**S4. "A live session writing in it" has no test.** *Fix*: run `for p in $(pgrep -f claude); do readlink /proc/$p/cwd; done | sort | uniq -c` before each merge. Tonight it showed sessions in this hub only.

**S5. Cap what a project note may do.** Notes "win where the two differ", so a note could switch off `/pcc`'s secrets check. Check 6 now warns when a gate's note is staged with other files. *Fix*: add to `/pcc`: "A note may add a check or change a command. It may not drop checks 1 or 7."

---

## Is Any Claim in the Situation False?

| Claim | Measured tonight | Verdict |
|---|---|---|
| 23 repos hold copies | 23 | Holds |
| 48 shipped files a repo may copy | 48 at `32fd6dc`; 57 with F4's two skills | Holds, now out of date |
| 0 to 20 copies equal to the hub's | 0 to 20 | Holds |
| 0 to 15 edited | 3 to 15 by exact content, renamed packages counted as edits | Not reproduced; say how it was counted |
| 21 repos with an unread notice | 22 | **False** |
| Largest notice 126,617 bytes; largest list 70,216 bytes; 0 of 21 lists split | Same | Holds |
| Few repos have the machine module at that path | 5 of 23 | Holds |
| Plugin agents read `sop-<agent>/` memory only | The request names `agent-memory/sop-code-reviewer` and not the old text | Holds |
| "A migrated repo no longer has" `.claude/commands/` | 7 repos keep commands of their own there | **False for 7**: `propagate_doctrine.py` still finds them and would push notices at them. Skip a repo whose settings enable `sop@tacsop` |
| `${CLAUDE_PLUGIN_ROOT}` resolves in a command and an agent | Resolved in both | Holds |
| Short command names stop working | `/pcc` → "no command with that name is available" | Holds. Agent names stop too: `Agent type 'code-reviewer' not found` |
| Wave 3: "one repo with uncommitted work" | 4, besides the one with no commit, counting anything beyond the mark and the notice | **False**: name all 4 in the ledger |

## Security

- **Reading `.claude/project/*.md`** gives no one new access. Whoever can write there can already write `CLAUDE.md`. What is new is a quieter place to weaken a gate (S5).
- **Doctrine notes at session start** come from the installed copy, so the step makes no network call. Nothing arrives until someone runs the update.
- **The real change is reach.** After tonight, one push to this public repo can put hook scripts into about 20 repos at their next update, and those scripts run without a prompt. Keep updates manual, protect `main` on GitHub, and read `git log -p <installed>..origin/main -- .claude .claude-plugin scripts` before updating.

## What Held

- `claude plugin install --scope project` where `settings.json` already enables the plugin: succeeds and leaves the tree clean, with two-space and four-space indentation.
- A worktree of an installed repo gets the plugin.
- `scripts/split_tasks.py` on scratch copies of all 21 lists: no task line lost, and no open item in the completed file. The only lines gone are 4 emptied sub-headings, in 2 repos.
- The migration script refuses a clone of the hub.
- CI: two repos' workflows mention `.claude/`, in comments only.

UNVERIFIED: whether a real model follows any of this text, because only a stub answered. Wave 2b covers it.
UNVERIFIED: anything on Windows or on another machine; this ran on one Linux host.
