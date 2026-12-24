# Review: Outgoing Doctrine Updates Against the Move to the Plugin

**Author**: code-reviewer
**Date**: 2026-12-23
**Type**: Config review
**Reviewed at**: `41a9004`. The hub moved during the review, which began at `32fd6dc`; a finding fixed on the way says so. The migration script was uncommitted and still growing. I read it where a finding turns on it and did not review it.
**Follows**: [the migration order](../plans/opord_armory_fleet_migration.md), tasks 1c and 4a to 4c

## Verdict

**GO-WITH-FIXES for the migration: 1 Critical, 11 Warning, 4 Suggestion.**

The old log cannot travel as it is. Of its 20 entries, 14 tell a repo to copy or patch a file the plugin now ships, and three of those, with draft B, tell it to paste a style kernel that the plugin now sends. One draft of eleven still needs sending: C, the test isolation tripwire. What the rest leave for a person fits in the checklist at the end, which runs in under a second per repo.

| Disposition | Entries (20) | Drafts (11) | Total |
|---|---|---|---|
| CARRIED | 1 | 2 | 3 |
| PARTLY | 13 | 7 | 20 |
| HANDS | 4 | 1 | 5 |
| WITHDRAW | 2 | 1 | 3 |

**How the counts were taken.** "Consumer" means one of the 23 repos on this machine that the push script finds and does not exclude. I read them with `grep` and read-only `git` commands, wrote nothing in any, and name none. Plugin behavior was tested with Claude Code 2.1.355 in a throwaway config folder, with a local script standing in for the model.

---

## Findings

### Critical

**C1. The unread notices tell a migrated repo to undo the migration.** 22 of 23 consumers hold `.claude/upstream-update.md`. The same 11 notices say all three of these: `cp -r` a shipped skill, run `adopt_doctrine.py`, and add a Style section to `CLAUDE.md`. `/sop:session-start` Step 3.6 then reads the file aloud and flags it "review before proceeding". The order's M3 lists what the script removes, and this file is not on the list. None of the 22 is in git, so a change made in a worktree and merged never touches them.
*Fix*: delete the notice in the repo's real checkout, once the checklist has run, and write every current heading to `.claude/doctrine-delivered`. Checklist R01 and R43 hold both. Every other clone owes the same deletion. The uncommitted migration script has begun to handle the notice; the order should say so.
`Evidence:` a read-only count over the 23 → `unread 22`, `cp a shipped skill: 11`, `names adopt_doctrine.py: 11`, `add a Style section: 11`, `tracked in git: 0`.

### Warning

**W1. The pull step prints nothing when the repo has no mark.** With `grep -vxFf .claude/doctrine-delivered`, a missing file gives an error on stderr and no headings, which reads as "nothing owed". `scripts/new_repo.py` writes no mark, so every seeded repo is in that state. A mark with Windows line endings fails the other way and prints all 20.
*Fix*: the guarded step under Question 3, tested in six states.

**W2. The mark records what was offered, not what was done.** All 23 marks hold 18 of the 20 headings, and 22 of those repos still hold the unread notice. On day one the pull step would print the two 2026-11-16 entries, one of which should be withdrawn, and hide the 18 nobody handled. 11 of the 23 marks are not in git, so a second clone has none.
*Fix*: run the checklist, then write the mark, then commit it. From then on the line means "handled here".

**W3. Every commit on `main` is now a release.** The plugin has no version field, so the commit is the version. The log's gates (one change per entry, a breaking change alone, the right to refuse) no longer apply to anything the plugin carries. It has already happened: `docs/tasks.md` says no entry carries display skill 1.3.0 while it is a draft, and the plugin ships 1.3.0 with `MINARD.md` marked "draft".
*Fix*: have each repo follow a release branch. `claude plugin marketplace add jhutchison0/tacsop#stable --scope project` writes `"ref": "stable"` into its settings. The hub then releases by moving `stable`, and rolls back by moving it back. **Decide before Wave 3**: the setting is written into every migrated repo, so it costs one word tonight and 23 edits later. `scripts/new_repo.py` needs the same line. The branch must exist on GitHub before the first install, and the order's ruling F1 allows a push of `main` only, so creating it is the lead's call. If nobody can ask tonight, migrate on `main` and accept the 23 edits. `stable` is a pointer nobody commits to, so the rule against permanent domain branches does not reach it.
`Evidence:` a local stand-in for the hub, plugin installed from `#stable` → a commit to `main` alone: `sop is already at the latest version (28c395e7a899)`; after `stable` moved: `updated from 28c395e7a899 to f9066fa7c960`.

**W4. A repo that widened its audit hook loses the audit unless someone moves its pattern.** Six consumers changed their copy to watch other folders instead (`scripts/` in four of them), and three watch files directly under `src/`. The plugin's hook ignored all of these when I began. `15520af` fixed the hook during this review: it now reads patterns from `.claude/project/audit-paths`. Two things are left. Nothing writes that file, so the audit still goes silent in those nine repos. And `shift-left-testing/SCRIPTS.md` ("Hook scope") and `ENFORCEMENT.md` still say to edit the hook, which a plugin consumer cannot do.
*Fix*: the second "before" command prints each old pattern. Copy it into `audit-paths`, relative to the repo root. Correct the two skill files.
`Evidence:` four files fed to the hook in a scratch repo. At `92a533d`: a log line for `src/pkg/b.py` only. At `945cf12` with `scripts/*.py` and `src/*.py` in `audit-paths`: lines for `scripts/a.py` and `src/c.py` as well, and none for `tools/d.py`.

**W5. Bare agent names stop working.** A migrated repo has `sop:code-reviewer`, not `code-reviewer`. 21 of 23 consumers hold team templates that use the bare names (79 template files in all), and no plugin component replaces the templates.
*Fix*: delete the templates the repo never edited, and prefix the names in the rest (R09). Skill names need no change: the bare name `verifying-claims` opened the plugin's skill.
`Evidence:` a stubbed call with `subagent_type: code-reviewer` → `Agent type 'code-reviewer' not found. Available agents: ... sop:code-reviewer, sop:proposer, ...`

**W6. Both old scripts work against a migrated repo.** Run there, `adopt_doctrine.py` put back 13 skill folders, `session-end.md`, the hook, and the hook's settings block, because it skips only what exists. `propagate_doctrine.py` fails in two directions. When every repo is migrated it prints `No downstream repos with .claude/commands/ found.` and exits 0. A migrated repo that keeps a command of its own, as 7 of 23 would, is still found and still sent a notice.
*Fix*: Question 2.

**W7. Tonight's date is the wrong delivery date for 8 repos.** Eight consumers already held `verifying-claims` or the Claim Style block, seven with a commit from October or November. Logging tonight for them puts sessions that ran under the kernel into the baseline. The order also keeps the date in an ignored file on one machine.
*Fix*: put a trailer in each repo's merge commit, `Claim-Style-Delivered: YYYY-MM-DD`. Where the skill was already there, use the date it landed: `git log --diff-filter=A --format=%as -- .claude/skills/verifying-claims/SKILL.md | tail -1`. R42 checks for the trailer.

**W8. The ask rules are not covered by tonight's ruling.** The lead lifted the hold on Claim Style and `verifying-claims`. Draft G, the `permissions.ask` rules, has its own hold (ARMORY O1 keeps the work release behind two checks on the work terminal). `scripts/new_repo.py` writes those rules into every seeded repo, and 19 consumers lack them. The uncommitted migration script takes its settings from the same function and leaves `ask` out, which is right.
*Fix*: pin that with a test, and leave `ask` alone until the lead rules. R26 finds the repos that would change.

**W9. Three shipped files still run bare `pytest`.** Draft A1 calls that a breaking defect in `/session-start` and fixes it there. `/pcc` check 2, `/sitrep`, and `test-runner` were left, and the plugin now ships them everywhere. `/pcc` is the gate before every push, so it can pass on another repo's environment. `docs/tasks-parked.md` files `test-runner` as P3 and names neither command.
*Fix*: `.venv/bin/pytest` in all three, the `/pcc` change in its own `[gate]` commit. Raise the task to P2.

**W10. A stale format document now outranks the plugin's.** `ec01e1e` landed during this review: the commands read a format from the repo if it is there, else from the plugin. That closes the channel gap for repos with no copy. 13 of 23 consumers hold a copy that lacks the Claims section or the Purpose column, and the command will prefer it (R11).
*Fix*: delete each unedited copy, and add the missing part to an edited one. Correct the order's M6, which still lists the format documents as copies that stay.

**W11. An edited kernel section needs a person, and there are nine.** In 9 of 23 consumers the kernel sections of `CLAUDE.md` hold lines that no hub version ever held: an accessibility rule that outranks density, a rule that every stochastic figure shows its 95% interval, a rule on interface text. The entries asked for this: 2026-08-27 says to add the override "under the CLAUDE.md block". The order's M3 says only that the script takes the kernels out, which would delete those rules. The uncommitted script does better: it keeps an edited section and names it. Until someone sorts it, that kernel loads twice.
*Fix*: correct M3's wording. For each section the script keeps, move the lines the repo wrote to a `## House Style: This Repo` section in the same file, then delete the rest. The first "before" command prints them. `.claude/project/` is the wrong home, because only a named command or agent reads it.
`Evidence:` each kernel section compared with every line `CLAUDE.md` has held in the hub's history → 14 repos with 0 foreign lines, 9 repos with 1 to 4.

### Suggestion

- **S1. Close the old log; do not edit it.** The protocol forbids rewriting entries. Move all 20 to `docs/doctrine-updates-archive.md` and start `docs/doctrine-updates.md` with none. Seeded repos then have nothing to catch up on, and an agent that opens the file reads one entry instead of 159,909 bytes.
- **S2. Ship the machine module from the plugin.** `machine.py` and its roster are the whole residue of the 2026-08-29 entry's Part 1. If `resolve_machine` took the config path as an argument, `/sop:session-start` could run the plugin's copy, and only the roster would stay in the repo.
- **S3. Drop unused copies of `lake-conventions`.** 13 consumers hold it, all 13 differ from the hub's, and in 2 no code or config names a lake or a home storage root. R34 prints both cases.
- **S4. Say that two agents gain the network.** The 2026-08-27 entry let a repo refuse `WebSearch` and `WebFetch` for its agents. The plugin gives them to `proposer` and `code-reviewer` everywhere. In 8 consumers at least one of the two lacks them today; the files do not say whether that is refusal or age. A repo that refuses adds both tools to `permissions.deny`.

---

## The Twenty Entries

IDs such as R13 are lines of the residue checklist, which holds each Detect command. "Do not follow" names the parts that would undo the migration.

| # | Entry | What it asks | Disposition | Residue, or the reason | Do not follow |
|---|---|---|---|---|---|
| 1 | 2026-11-16, module leak | Fix two leaks in the copied `test_notebooks.py` | **HANDS** | Copy the module at `cb7617d` or later (R29, R30). No consumer here owes it | None |
| 2 | 2026-11-16, tour correction | Copy the module at `2ce95e6`; follow added rules | **WITHDRAW** | `2ce95e6` has both leaks entry 1 fixes. Entry 1 replaces its copy step; its rules wait for the notebook skill | Row 1 |
| 3 | 2026-11-14, notebook tour | Build a tour; copy the module at `8c3b69a` | **WITHDRAW** | Superseded twice in two days, and optional. The notebook skill replaces it when it leaves draft | Row 1 |
| 4 | 2026-10-04, state block | Move state out of the config; patch four commands | **PARTLY** | Move `active_work` to `## Focus` and delete the block (R13, R14). Take dated "latest" lines out of the orientation files (R16) | Rows 2 to 4, 6, 8, 9 |
| 5 | 2026-10-04, operating picture | Copy the skill; paste the kernel; start a gap register | **PARTLY** | Start `docs/gaps.md` (R10). Move `known_issues` into it (R13) | Rows 1, 2, 5; the `cp -r` line |
| 6 | 2026-09-18, CI fix | Add `--clear` to `uv venv` in CI; re-copy a skill | **PARTLY** | Add the flag to the workflow (R22) | Row 2; step 2 |
| 7 | 2026-08-30, home storage | Copy `lake-conventions`; declare scope; name variables | **HANDS** | Refresh the copy where code uses it, delete it where none does (R34). Declare `project.scope` (R35) | None; this skill stays a copy |
| 8 | 2026-08-29, machine identity and lake | Add a roster, a module, Step 1.5; lake skill for work repos | **PARTLY** | Add `machines:` to the config (R15). Work repos that write to the lake: add the preflight (R36) | Row 4 |
| 9 | 2026-08-27, figure style | Copy a skill, a kernel, two tool lines, a hook | **PARTLY** | Carry the repo's own display rule out of the kernel block (R04, W11). Delete the copied hook test (R06) | Rows 1 to 5, 7 to 10 |
| 10 | 2026-08-21, link graph | Copy a skill; add two `/pcc` checks; version `.claude/` | **PARTLY** | Track `.claude/settings.json` in git, or no clone gets the plugin (R19). Move a local check 5 allowlist to `.claude/project/pcc.md` | Rows 1 to 3 |
| 11 | 2026-08-03, uv | Move the machine and the docs to uv; copy two skills | **PARTLY** | Rewrite setup lines (R23, R24). Rebuild a venv that sits on pyenv or conda (R40) | Rows 3, 4 |
| 12 | 2026-07-20, rename, plans, prose | Re-copy a helper; copy formats; paste a kernel; add the cruft list | **PARTLY** | Delete the helper (R02). Delete or refresh a stale plan format (R11). Keep `## Cruft Words`, which kernel rule 5 cites (R12). Rename an old hub clone (R41) | Part 1 row 1; Part 2 rows 3, 5; Part 3 rows 1, 2, 4 |
| 13 | 2026-06-28, line endings | Add `.gitattributes` | **HANDS** | Copy the file and renormalize (R21) | None |
| 14 | 2026-06-28, branching | Copy a skill; add a principle; audit old branches | **PARTLY** | Delete merged branches, or say why one stays (R27) | Row 1; the principle's link to a skill path |
| 15 | 2026-05-29, Windows | Re-copy the hook and helper; patch `logger.py` | **PARTLY** | Catch `ZoneInfoNotFoundError` (R31). Add `tzdata` (R32) | Steps 1, 2 |
| 16 | 2026-05-19, buildout | Copy 23 artifacts | **PARTLY** | Hold `LANGUAGE.md` and `CONTEXT.md` (R10). Ignore three paths (R20). Python 3.11 (R25). Delete single-file skills (R05) | Sections 5 to 9 and 23; the skill copies in 1 to 3 |
| 17 | 2026-04-21, agent output | Send reviews to `docs/reviews/` | **PARTLY** | Refresh `decision-scientist.md`, which the plugin does not ship (R37) | Steps 2 to 4 |
| 18 | 2026-03-31, git sync | Add `git fetch && git pull` to `/session-start` | **CARRIED** | In the shipped Step 4 | All |
| 19 | 2026-03-26, decision science | Offer a scoring module, an agent, a team | **HANDS** | Opt-in. A repo that copied the module owes a crash fix (R33). Its agent stays a copy (R37) | None |
| 20 | 2026-03-24, planning | Update `/task`; copy `proposer`; add Step 3.6 | **PARTLY** | Correct command and agent names in the repo's own docs (R07, R08, R09). Delete the last notice (R01) | All three copies |

`Evidence:` `git show <commit>:tests/unit/test_notebooks.py | grep -c withheld` → `8c3b69a` 0, `2ce95e6` 0, `cb7617d` 4.

---

## The Eleven Drafts

| Draft | What it asks | Disposition | Residue, or the reason | Send? |
|---|---|---|---|---|
| A1, venv pytest in `/session-start` | Patch one line | **PARTLY** | A repo whose environment is not `.venv` names its test command in `.claude/project/session-start.md` and `pcc.md` (R17) | Drop. See W9 |
| A2, tool checks | Patch one block | **CARRIED** | In the shipped Step 4 | Drop |
| B, `verifying-claims` | Copy a skill; paste the kernel; patch four files | **PARTLY** | Delete or refresh a session format with no Claims section (R11). Record the delivery date (R42). Row 5's paste would load the kernel twice | Drop |
| C, isolation tripwire | Copy two test files; patch `addopts` | **PARTLY** | Add `tests/isolation.py`, its test, and two `addopts` tokens (R28) | **Send**, rewritten |
| D, pin `uv pip` | Copy two skills; pin commands in docs | **PARTLY** | Add `--python .venv` in the repo's own docs and scripts (R23) | Drop |
| E, Purpose column | Patch `/task`; copy two formats | **PARTLY** | Delete or refresh the two plan formats (R11) | Drop |
| F, private terms | Patch `/pcc` and five files; write a list | **PARTLY** | Write the list on each machine (R39). Refresh `decision-scientist.md` (R37) | Drop |
| G, ask rules | Add `permissions.ask` | **HANDS** | Add the four rules (R26), once the lead rules (W8) | Hold |
| H, audit hook fixes | Copy the hook and its test | **CARRIED** | Both fixes are in the shipped hook. W4 is a separate loss | Drop |
| P, prompt audit | Patch eleven skills, three commands, an agent | **PARTLY** | Trim a `CLAUDE.md` over 200 lines (R18). Running `/doctor prompt-audit` is advice | Drop |
| Tour correction, 2026-11-15 | Correct the tour entry | **WITHDRAW** | Superseded on 2026-11-16 by entry 2, as its own Status line says | Drop |

P's Detect also prints two of the hub's own skills, which keep a `## Sources` heading, so no consumer could have cleared it.

### Entries the task lists still owe

| Task line | Now |
|---|---|
| Draft the breaking entry for display skill 1.2.0 | Drop. The plugin carries the skill and the reworded kernel together |
| "Until then no doctrine entry carries 1.3.0" | No longer holds anything back (W3). Settle 1.3.0, or release from `stable` |
| Entries for the picture skill 0.1.3 and `verifying-claims` 1.0.1 | Drop. Carried |
| Whether the two 2026-11-16 entries go to this machine's repos | No. R29 and R30 print nothing in any of the 23 |
| Notebook skill 1.0.0 with an entry; a module change as a correction entry | The skill joins the plugin when it leaves draft. The module change is HANDS: 13 consumers hold the file |
| Mutation battery fix as an entry | Drop the entry. Fix the skill |
| Ruff rewrites Markdown skill copies | The copies go, so the hazard goes, except for `lake-conventions` |
| Bless a config profile mechanism, or not | More urgent. `configuration-management` now ships the disputed rule to every repo |
| Reconcile the arithmetic in the 2026-08-21 entry; acknowledge a harvested lesson in an entry | Close both. The entries go to the archive |
| Watch the link-graph skill for drift across four copies | Closes when those repos migrate |

---

## Question 1: What Still Needs Sending

**One draft: C.** It needs a person because the plugin cannot put a file in `tests/`, and because the first armed run has to be read: each log line is either a test that reaches the real world or a folder to allow. 17 consumers lack it. It should not be part of the scripted migration. Gap G4 still blocks one sentence, "armed only while a test runs", which no test proves.

In the new shape an entry is short. It names the action, the Detect, and the undo, and nothing the plugin carries:

```markdown
## YYYY-MM-DD: Stop a Test From Deleting Real Files

A test suite deleted about 138 GB of real data. `tests/isolation.py` makes a test fail when it
deletes outside its own folder, opens a network connection, or loads the real `.env`.

**Who**: a repo with a pytest suite.
**Owed when this prints**: `grep -qs 'tests\.isolation' pyproject.toml || echo owed`
**Do**: the four steps under "Adopting Downstream" in the shift-left-testing skill's `ISOLATION.md`.
**Undo**: take the two tokens out of `addopts` and delete the two files.
```

**One new entry is needed later, for the other machines**: "take the workflow from the plugin". Their repos cannot pull a note from a plugin they lack, so it is the last thing the old channel sends. Tonight's rulings cover this machine only. Ask the lead before writing it.

## Question 2: What the Protocol and the Scripts Should Become

**`docs/propagation-protocol.md`: one page.** Keep three parts and cut the rest.

| Section today | Then |
|---|---|
| What Counts as Doctrine | Keep |
| Evaluation Gate, Batching Rules, Tone | One test: "must a person do something in the repo that a plugin update cannot?" An entry has Who, Owed when, Do, Undo |
| Cycle Anatomy, Discovery, Append Mode, Delivery Mark | Cut. Replace with: merge to `main`, move `stable`, and each repo updates |
| Version Coordination | Replace: the commit is the version, and `stable` is the release (W3) |
| Rollback | Replace: move `stable` back. A REVERT entry only for something done by hand |
| Roster | Keep as history. The live list comes from the script below |

**`scripts/propagate_doctrine.py`: freeze now, delete when the last machine migrates.** The trap in the brief is real, and it cuts both ways (W6). Do not teach it a second way to find repos. Make two small changes until it goes: skip any repo whose `.claude/settings.json` names `sop@tacsop`, and exit 1 when it finds no repo.

Its one lasting job, knowing who is out there, has a better source. Claude Code keeps a registry: `~/.claude/plugins/installed_plugins.json` lists, for each repo, its path and the commit it has. About 20 lines (est.) can print every migrated repo on a machine, how far it trails `stable`, and what its checklist still prints. A clone that has the setting and never installed the plugin is missing from the registry, so search `.claude/settings.json` files for `sop@tacsop` as well; the difference between the two lists is the clones with no workflow at all. Both see one machine, as the old scan did, so gap G3 stays open.
`Evidence:` two scratch repos, one updated → `project f9066fa7c960 repo`, `project 28c395e7a899 repo2`.

**`scripts/adopt_doctrine.py`: refuse in a plugin repo now, then delete.** Its last use is the ARMORY rollback, "or run `adopt_doctrine.py` to go back to copies". The order's own undo, `git revert -m 1 <merge>`, does that better, because it restores the repo's edited copies and not the hub's. The two scripts are 743 lines, held by 94 test functions. The migration script imports `propagate_doctrine.py`, so those two go together.

## Question 3: The Pull Channel

**Adopt it, with the fixes below, and let the Detect commands lead.** The mechanism works. `${CLAUDE_PLUGIN_ROOT}` resolved in the text of `/sop:session-start`, the installed copy holds `docs/doctrine-updates.md`, and in the hub, where the variable is empty, the step printed nothing.

| What fails | Seen? | Fix |
|---|---|---|
| No mark: an error and no headings | Yes (W1) | Say `NO MARK`, and list everything |
| The mark says offered, not done | Yes (W2) | Rewrite each mark after the checklist runs |
| A stale plugin prints nothing, as a current one does. Updates run by hand, per repo, and are off by default | Yes: after one repo updated, a second on the same machine kept the old commit | Print the commit the log was read from. Compare it with `stable`, not `main`, or every hub session doc reads as an update |
| A clone where the plugin was never installed has no `/sop:session-start`, so nothing can tell it | Yes: "no command with that name is available", and no kernels | One line in the repo's own `CLAUDE.md` with both install commands |
| Every repo sees every entry, including ones not meant for it | By design | Run the entry's "Owed when" line first |
| An agent told to read an entry opens the whole log, about 40,000 tokens (est., 4 characters a token) | Not tested | S1, and print headings only |
| It runs only when someone types the command | By design | Accept |

The guarded step, tested with no mark, an empty mark, a full mark, a full mark with Windows line endings, a mark two short, and an empty variable:

```bash
root="${CLAUDE_PLUGIN_ROOT}"; mark=.claude/doctrine-delivered; log="$root/docs/doctrine-updates.md"
if [ -f "$log" ]; then
  [ -s "$mark" ] || echo "NO MARK: $mark is missing or empty, so every entry below counts as not handled"
  tr -d '\r' < "$log" | grep -E '^## [0-9]{4}-[0-9]{2}-[0-9]{2}:' | while IFS= read -r h; do
    cat "$mark" 2>/dev/null | tr -d '\r' | grep -qxF -- "$h" || echo "NOT HANDLED: $h"
  done
  echo "read from the plugin at $(basename "$root")"
fi
```

`Evidence:` headings printed → no mark 20, empty 20, full 0, Windows endings 0, two short 2, empty variable 0 lines.

**The better half of the idea is the Detect, not the mark.** A mark is a promise that someone did the work. A Detect asks the repo. The [proposal](../plans/20261223_fleet_migration_proposal.md) written beside this review reached the same answer on its own, and names the script `scripts/owed.sh`. Ship the checklist below as that script, and `/sop:session-start` runs it: a new entry is a new line, a finished one goes quiet by itself, and no mark can go stale. Keep the mark only for an entry no command can check. Its weak point is a Detect that is wrong for one repo and nags forever, so let a repo list the IDs it declines in `.claude/project/declined`. It is a script, so the freeze on new skills and CONOPs does not cover it.

## Question 4: What Is Wrong Today

| Where | What is wrong | Fix |
|---|---|---|
| Entries 2 and 3 | They pin `2ce95e6` and `8c3b69a`, which print a reader's private value into test output | Archive (S1). Entry 1 is right |
| Entry 12, Known Issue | Says the fix for the `exponential()` crash is pending. It landed 2026-11-14 (`acdab6e`), and no entry told the repos that copied the module. 2 consumers still have the crash | R33 |
| Entries 6 and 11 | Their snippets run `uv pip install` with no target, the defect draft D exists to fix | Archive. The shipped skills are right |
| Entry 10, step 3 | Quotes a `sed` range and an allowlist line that check 5 no longer has | Archive |
| Entry 8 | Tells personal repos to skip Part 2. Entry 7 retired that a day later | Archive |
| Entries 13 to 16 | Paths start with `utils`, the hub's old name | Archive |
| `/pcc` check 2, `/sitrep`, `test-runner` | Bare `pytest` | W9 |
| `shift-left-testing/SCRIPTS.md` ("Hook scope") and `ENFORCEMENT.md` | Say to edit a hook file the repo no longer has | W4 |
| `README.md` "Line of Effort 2", `CONTEXT.md`, `LANGUAGE.md` ("Propagation", "Downstream Repo", "Upstream Update", "Append Mode") | Describe the push channel as the way doctrine travels | Rewrite with the protocol, task 4b |
| The log's own header | "Downstream repos are notified via `.claude/upstream-update.md`" | Rewrite with S1 |

---

## Residue Checklist

The de-duplicated residue of every PARTLY and HANDS row. A printed line is owed; no output means done.

**Before the migration script**, because it removes what these read:

```bash
SOP="${SOP:-$HOME/projects/github/tacsop}"
# The repo's own lines inside the kernel sections (older hub wording also prints): move the repo's own out first
awk '/^## /{k=/^## (Prose|Figure|Claim|Picture) Style$/} k' CLAUDE.md | grep -vxFf "$SOP/CLAUDE.md" | grep .
# An audit hook that watches something other than one package under src/ (W4)
grep -nE '^ +\*/.*\) ;;' .claude/hooks/post-tool-shift-left-audit.sh 2>/dev/null | grep -vE '[0-9]: +\*/src/[^/|]+/\*\.py\) ;;'
# An agent that has no network today and is about to gain it (S4)
grep -L WebFetch .claude/agents/{proposer,code-reviewer}.md 2>/dev/null
```

**After it**, from the repo's root, in bash:

```bash
SOP="${SOP:-$HOME/projects/github/tacsop}"   # the hub checkout, or the plugin's installed folder
say() { sed "s/^/$1  /"; }
has() { git ls-files -- "$@" | grep -q .; }
cfg=config/project.yaml; docs="CLAUDE.md CONTEXT.md README.md LANGUAGE.md .claude/README.md"
ours='session-start|session-end|sitrep|task|pcc|pci'; agents='test-runner|code-reviewer|proposer|python-prototyper'

# A. The copy channel is gone
ls .claude/upstream-update.md 2>/dev/null | say R01
ls scripts/adopt_doctrine.py tests/unit/test_adopt_doctrine.py 2>/dev/null | say R02
grep -n 'post-tool-shift-left-audit' .claude/settings.json 2>/dev/null | say R03
grep -nE '^## (Prose|Figure|Claim|Picture) Style' CLAUDE.md 2>/dev/null | say R04
ls -d .claude/skills/{session-end,shift-left-testing,configuration-management,python-venv-management}.md 2>/dev/null | say R05
git grep -lE '(session-start|session-end|sitrep|pcc|pci)\.md|post-tool-shift-left-audit|SKILLS_FRAMEWORK' -- tests | xargs -r grep -L skipif | say R06
cat $docs .claude/teams/*.md docs/tasks.md docs/tasks-parked.md 2>/dev/null | grep -oE '\.claude/(skills|commands|agents|hooks)/[A-Za-z0-9_./-]*[A-Za-z0-9_-]' | sort -u | while read -r p; do [ -e "$p" ] || echo "$p"; done | say R07
grep -lE "(^|[^A-Za-z0-9:/._-])/($ours)\b" $docs 2>/dev/null | say R08
grep -lE "(^|[^A-Za-z0-9:/_-])($agents)\b" .claude/teams/*.md 2>/dev/null | say R09

# B. What the shipped commands read
for f in $cfg CONTEXT.md LANGUAGE.md docs/tasks.md docs/gaps.md; do [ -e "$f" ] || echo "$f"; done | say R10
{ grep -L '^## Claims' docs/session-doc-format.md; grep -L '| Task | Purpose |' docs/plans/{CONOP,OPORD}-FORMAT.md; } 2>/dev/null | say R11
grep -L '^## Cruft Words' LANGUAGE.md 2>/dev/null | say R12
grep -nE '^state:|^ +(active_work|known_issues|last_session):' $cfg 2>/dev/null | say R13
grep -L '^## Focus' docs/tasks.md 2>/dev/null | say R14
grep -L '^machines:' $cfg 2>/dev/null | say R15
grep -nEi '(most recent|latest)[^.]*20[0-9]{2}-[0-9]{2}-[0-9]{2}' $docs 2>/dev/null | cut -c1-90 | say R16
has 'tests/*.py' && [ ! -x .venv/bin/pytest ] && ! grep -qs pytest .claude/project/{session-start,pcc}.md && echo 'no .venv/bin/pytest' | say R17
[ "$(cat CLAUDE.md 2>/dev/null | wc -l)" -gt 200 ] && wc -l CLAUDE.md | say R18

# C. Settings, git, CI
for f in .claude/settings.json .claude/doctrine-delivered; do has "$f" || echo "$f is not in git"; done | say R19
git check-ignore -q .claude/project/x.md && echo '.claude/project/ is ignored' | say R19
for f in .claude/audits/x .claude/agent-memory/x .claude/settings.local.json; do git check-ignore -q "$f" || echo "$f"; done | say R20
has .gitattributes || echo .gitattributes | say R21
grep -lE 'setup-uv' .github/workflows/*.y*ml 2>/dev/null | xargs -r grep -nE '^[^#]*uv venv' /dev/null | grep -v -- '--clear' | say R22
git grep -nE 'uv pip (install|sync|uninstall)' -- CLAUDE.md README.md CONTEXT.md docs/design src scripts Makefile | grep -v -- '--python' | cut -c1-90 | say R23
{ grep -nE '(^|[^v] )pip install|python3? -m venv' CLAUDE.md README.md; grep -nE 'package_manager: *"?pip"?' $cfg; } 2>/dev/null | cut -c1-90 | say R24
grep -nE 'requires-python.*3\.([0-9]|10)\b' pyproject.toml 2>/dev/null | say R25
grep -L 'git clean' .claude/settings.json 2>/dev/null | say R26
git for-each-ref --merged HEAD --format='%(refname:short)' refs/heads | grep -vxE "main|master|dev|develop|$(git branch --show-current)" | say R27

# D. Code and skills that stay copies
has 'tests/*.py' && ! grep -qs 'tests\.isolation' pyproject.toml pytest.ini setup.cfg tox.ini && echo tests/isolation.py | say R28
git ls-files '*test_notebooks.py' | xargs -r grep -L withheld | say R29
git grep -nF 'assert isinstance(value, ast.Constant) and value.value is None' -- '*test_notebooks.py' | cut -c1-90 | say R30
git grep -lF 'ZoneInfo(' -- src | xargs -r grep -L ZoneInfoNotFoundError | say R31
git grep -qF 'ZoneInfo(' -- src && grep -L tzdata pyproject.toml 2>/dev/null | say R32
git grep -l 'def exponential' -- '*value_functions.py' | xargs -r grep -L 'abs(rate) <' | say R33
[ -d .claude/skills/lake-conventions ] && diff -rq .claude/skills/lake-conventions "$SOP/.claude/skills/lake-conventions" | say R34
[ -d .claude/skills/lake-conventions ] && ! git grep -qiE '(^|[^f])lake|s3://|HOME_[A-Z]+_ROOT' -- src scripts config && echo 'lake-conventions held, no code uses it' | say R34
git grep -qE 'HOME_[A-Z]+_ROOT' -- src scripts && grep -L '^  scope:' $cfg | say R35
git grep -qE 's3://|lakehouse' -- src scripts && [ ! -e scripts/lake_preflight.py ] && echo scripts/lake_preflight.py | say R36
ls .claude/agents/decision-scientist.md 2>/dev/null | xargs -r grep -L 'owns the sensitivity' | say R37

# E. This machine, once
command -v jq >/dev/null || echo jq | say R38
[ -s "${TACSOP_PRIVATE_TERMS:-$HOME/.config/tacsop/private-terms}" ] || echo private-terms | say R39
grep -HE '^home = .*(pyenv|conda|miniforge|mambaforge)' .venv/pyvenv.cfg 2>/dev/null | say R40
ls -d "$HOME/projects/github/utils" 2>/dev/null | say R41

# F. Last
git log -1 --format=%h --grep='^Claim-Style-Delivered: ' | grep -q . || echo 'no Claim-Style-Delivered trailer' | say R42
grep -E '^## [0-9]{4}-[0-9]{2}-[0-9]{2}:' "$SOP/docs/doctrine-updates.md" | while IFS= read -r h; do grep -qsxF -- "$h" .claude/doctrine-delivered || echo "$h"; done | cut -c1-80 | say R43
```

| ID | Do this | From | Owed in |
|---|---|---|---|
| R01 | Delete the notice, last of all | 20, finding C1 | 22 |
| R02 | Delete the helper and its test | 12, 15, 16 | 1 |
| R03 | Take the audit hook's block out of settings, or it fails on every write | 16 | 17 |
| R04 | Delete the four kernel sections, after the first "before" command | 5, 9, 12, draft B | 17 |
| R05 | Delete the single-file skill | 16 | 4 |
| R06 | Delete a test that only pinned a removed file, or skip it when the file is absent. The repo's own suite, before and after, is the real check | 4, 9, drafts A2, B, F, H | 10 |
| R07 | Name the skill or command, not its old path | 10, 14, 16, 20 | 0 |
| R08 | Write `/sop:pcc` for `/pcc`, and so on | 20 | 22 |
| R09 | Delete an unedited team template; write `sop:code-reviewer` in the rest | 17, 20 | 21 |
| R10 | Write the file | 5, 16 | 12 |
| R11 | Delete the copy if the repo never edited it; otherwise add the missing part (W10) | 12, drafts B, E | 13 |
| R12 | Add the hub's Cruft Words section | 12 | 0 |
| R13 | Move each line to its home and delete the key. A repo that keeps `known_issues` as an archive on purpose is done | 4, 5 | 6 |
| R14 | Start a `## Focus` section | 4 | 10 |
| R15 | Add the roster, with no username in it | 8 | 9 |
| R16 | Replace the dated line with the command that measures it | 4 | 1 |
| R17 | Name the test command in `.claude/project/session-start.md` and `pcc.md`. In a clone with no venv yet, build it | draft A1 | 3 |
| R18 | Trim `CLAUDE.md` to 200 lines. Advice, not a gate | draft P | 12 |
| R19 | Track the file. An ignored `settings.json` leaves every other clone with no plugin | 10 | 11 |
| R20 | Add the path to `.gitignore`; the plugin's hook writes there | 16, draft C | 8 |
| R21 | Copy `.gitattributes`, then `git add --renormalize .` in its own commit | 13 | 4 |
| R22 | Add `--clear` | 6 | 2 |
| R23 | Add `--python .venv` | 11, draft D | 10 |
| R24 | Rewrite the line for uv | 11 | 5 |
| R25 | Raise the minimum to 3.11, once CI has it | 16 | 2 |
| R26 | **Wait for the lead** (W8) | draft G | 19 |
| R27 | Delete the merged branch, unless the lead is keeping it | 14 | 18 |
| R28 | **By hand, later** (Question 1) | draft C | 17 |
| R29, R30 | Copy the module at `cb7617d` or later; set its three constants | 1 | 0 |
| R31, R32 | Catch `ZoneInfoNotFoundError`; add `tzdata; sys_platform == 'win32'` | 15 | 4 |
| R33 | Copy the hub's `exponential()` | 12, 19 | 2 |
| R34 | Refresh the copy, or delete it where no code uses it | 7 | 13 |
| R35 | Add `scope: personal` under `project:` | 7 | 0 |
| R36 | Copy the preflight and its test, in a work repo that writes to the lake | 8 | 0 |
| R37 | Copy the hub's `decision-scientist.md` | 17, 19, draft F | 6 |
| R38 | Install `jq`, which both hooks need | draft H | 0 |
| R39 | Write the private-term list | draft F | 0 |
| R40 | Rebuild the venv on a managed interpreter | 11 | 0 |
| R41 | Rename the hub clone and reset its remote | 12 | 0 |
| R42 | Put the trailer in the merge commit (W7) | draft B | 23 |
| R43 | Write the heading, once its work is done or refused | All | 23 |

"Owed in" counts the 23 consumers before migration. R03, R05, and R07 change once the script removes the copies.

**The commands were proved both ways.** In a scratch repo built to owe everything, every ID printed except R20 and R38, which I set off separately. In a repo written by `scripts/new_repo.py`, only R17 (no venv yet), R19 (no mark), R42, and R43 printed; with the trailer, the mark, and a venv in place, nothing did.
`Evidence:` the script run on both repos, and over the 23 consumers in about 2 seconds.

**Residue with no reliable Detect**, left to a reader:

- Counts of tests or repos kept in orientation files (entry 4, row 7). The entry's own pattern also prints true sentences.
- A repo's own allowlist or range in its old `/pcc` check 5 (entry 10). The script should name an edited `pcc.md`, and its lines go to `.claude/project/pcc.md`.
- A license file copied from the hub before 2026-07-20 (entry 12).

---

## Not Checked

- **The migration script.** C1, W4, W8, and W11 are requirements on it, not a review of it.
- **A real model in a migrated repo.** Command text, agent names, and skill names were read from requests sent to the stand-in. Wave 2 covers the rest.
- **Windows.** Neither the hooks nor the checklist ran there.
- **Repos on other machines.** Every count is this machine's.
