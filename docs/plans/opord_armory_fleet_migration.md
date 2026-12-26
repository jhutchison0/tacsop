# OPORD ARMORY: Move the Fleet Onto the Plugin

**Status**: Complete (2026-12-24), with eight repos left out for the reasons under Wave 3
**Date**: 2026-12-23
**Lead**: John Hutchison. Session lead, with authority until the morning of 2026-12-24: the agent that wrote this.
**Parent CONOP**: [conop_armory_template_fixes_and_pull_channel.md](conop_armory_template_fixes_and_pull_channel.md)

This repo is public. Repos are counted here, never named. The per-repo ledger is in the gitignored hold folder.

---

## 1. Situation

ARMORY planned a 30-day pilot on one new repo, then a ruling on the rest. On 2026-12-23 the lead changed Wave 3: the pilot is every repo on this machine, tonight.

**The lead's rulings, 2026-12-23**

| ID | Question | Ruling |
|---|---|---|
| F1 | What may be pushed? | This hub's `main`, once the suite and `/pcc` check 7 pass. No other repo |
| F2 | How does the change land? | A topic branch per repo, checks, then one local merge commit into the branch that repo has checked out |
| F3 | Claim Style and `verifying-claims`, held since 2026-10-01 for OVERWATCH task 2d | The hold is lifted for this channel. The delivery date is logged per repo, so transcripts before it stay the baseline |
| F4 | Which skills join the plugin? | `python-venv-management` and `configuration-management`. `lake-conventions` stays a copy. This amends D2 |

These replace, for this machine's repos: ARMORY's "What We Do NOT Build: migration of the existing consumers", D4's "only a repo seeded without copies may install it", and D7's wait for Wave 4. The freeze (O4) stands: no new skill, no new CONOP.

**What was measured on 2026-12-23**

| Fact | Value |
|---|---|
| Repos on this machine that hold copies | 23, with this hub and the one excluded repo left out |
| Files the plugin ships that a repo may hold a copy of | 48 |
| Copies equal to the hub's current file, per repo | 0 to 20 |
| Copies edited in the repo, per repo, package name set aside | 0 to 15 |
| Repos with an unread doctrine notice | 22, the largest 126,617 bytes |
| Repos whose task list is split | 0 of 21 that keep one |
| Largest task list | 70,216 bytes |

**What the measuring found that the CONOP does not say**

1. **The shipped commands assume a seeded repo.** `/sop:session-start` runs `<package>.utils.machine`. Few of the repos have that module at that path.
2. **Agent memory would be lost.** A plugin agent reads `.claude/agent-memory/sop-<agent>/`. A copied agent wrote to `.claude/agent-memory/<agent>/`. Seen live with a probe plugin; the old folder is not read, and nothing says so.
3. **The push script no longer fits.** `propagate_doctrine.py` finds repos by `.claude/commands/`. Most migrated repos no longer have that folder, and 7 keep it for commands of their own, so it would miss the first and still send notices to the second.
4. **The plugin can carry the doctrine notes itself.** `${CLAUDE_PLUGIN_ROOT}` resolves inside a command and an agent (probed live), and the install holds the whole hub, `docs/doctrine-updates.md` included.
5. **Short names stop working.** `/session-start` is `/sop:session-start` in a migrated repo, and `code-reviewer` is `sop:code-reviewer`.
6. **Some suites must not run whole.** One selects tests that drive hardware, and others reach live services. The shipped steps ran the whole suite.

---

## 2. Mission

The session lead, with the existing roster, moves this machine's repos from copied workflow files to the `sop` plugin and splits their task lists by the morning of 2026-12-24, in order to let the hub publish doctrine once and let each repo draw it.

---

## 3. Execution

### Commander's Intent

- **Purpose**: one place to change doctrine, no copies to keep current, and a session start that reads less.
- **Key tasks**: fit the plugin to repos it did not seed; keep every project-specific line; prove one repo in a live session before the rest; leave a channel for the few things a plugin cannot do.
- **End state**: a migrated repo holds no copy of a file the plugin ships. What is its own sits in `.claude/project/`. Its suite passes as it did before. Its task list is three files. This hub holds the doctrine and no longer pushes copies.

### Design

- **M1. Project notes.** Each shared command and agent first reads `.claude/project/<its name>.md` if the repo has one. The notes add to the shared steps and win where the two differ, except that none may drop `/pcc` check 1, 2 or 7. A line belongs there only if it names something that repo alone has. `/pcc` check 5 reads the notes for dead paths.
- **M2. A repo asks what it owes.** `scripts/owed.sh` travels in the plugin, and `/sop:session-start` runs it. It reads the repo and prints one line for each thing only that repo can change. No list of what was delivered exists to go stale. This replaces the notice file and its mark.
- **M3. Two scripts do the mechanical part**, dry unless `--write`. `scripts/migrate_to_plugin.py <repo>` deletes a copy only when this hub's history holds that content, and keeps and names every edited one. It turns the plugin on, takes the unedited style kernels out of `CLAUDE.md`, and deletes a notice that holds only hub text. `scripts/split_tasks.py <repo>` moves finished and P3 tasks to files of their own and stops if one line is unaccounted for. Neither commits.
- **M4. A person sorts every edited copy** before it goes. What is the repo's own moves to `.claude/project/`, to `CLAUDE.md`, or to a file of its own.
- **M5. Agent memory is copied**, not moved, to the name a plugin agent reads. Most of it is untracked, so the script runs a second time in the real checkout after the merge.
- **M6. The format documents travel in the plugin.** A command reads the repo's own copy if it has one, else the plugin's. `lake-conventions` stays a copy, and `owed.sh` says when it is stale.
- **M7. The audit hook reads `.claude/project/audit-paths`**, because nine of the repos had pointed their own copy of the hook at other folders.
- **M8. A shared step runs the test command the repo's `CLAUDE.md` names**, and the whole suite only when it names none.

### Concept of Operations

```mermaid
flowchart LR
    W1[Wave 1: fit the plugin] --> P[push hub main] --> W2[Wave 2: one repo, live]
    W2 --> C{Works live?}
    C -->|yes| W3[Wave 3: the rest, in batches]
    C -->|no| F[fix hub, push] --> W2
    W3 --> W4[Wave 4: shrink the hub's own machinery]
```

The riskiest assumption is that a repo the hub did not seed can live on the plugin. Wave 2 tests it on one real repo, in a live session, before a second repo changes.

### Wave 1: Fit the Plugin

- **Team**: `feature-development`. The session lead edits `.claude/`; `python-prototyper` writes the script; `test-runner` confirms; `code-reviewer` gates.
- **Preconditions**: the hub's suite is green; this order has had one `proposer` and one `code-reviewer` round.

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 1a. Project notes | A repo keeps its own rules without a copy | `topic/armory-fleet` | A test fails first: each shipped command and agent names its own `.claude/project/<name>.md` |
| 1b. `/session-start` in any repo | Every repo can start a session | Same branch | Runs to Step 5 in a repo with no machine module, no gap register, no upstream, and no parked file, and prints no error |
| 1c. What a repo owes (M2) | A repo learns what it must do by hand | Same branch | Each check fires on its own fault and no other, a finished repo hears nothing, and so does this hub |
| 1d. Two skills join | Closes the copy channel for them | F4 | The marketplace test's list holds twelve; `test_shipped_text.py` passes on both |
| 1e. The scripts (M3 to M5) | Migrations here and on the other machines | `python-prototyper`, test-first | Dry run writes nothing; a second run changes nothing; an edited copy is kept and named; a lost task line stops it |

- **Exit criterion**: suite green with and without `CI=true`, one `code-reviewer` GO, pushed.
- **Checkpoint**: the pushed merge commit. Owner: the session lead.

### Wave 2: One Repo, Live

- **Team**: the session lead.
- **Preconditions**: Wave 1 is pushed, and the repo's suite has a result from before the change.

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 2a. Migrate one repo | Shows whether the design holds | A consumer with edited commands, tests that pin workflow files, and no unsaved work | Its suite gives the same result as before, less the tests that only held copies |
| 2b. Use it | Whether to go on | `claude -p` in the merged checkout, with tests, fetch, and pull refused on the command line | The model states Claim Style rule 4 with no file opened; `/sop:session-start` reaches Step 5 and applies the project notes; an agent reads its old memory |

- **Exit criterion**: all three seen, and the fixes they call for are pushed.
- **Checkpoint**: the merge commit in that repo. Owner: the session lead.

### Wave 3: The Rest

- **Team**: the session lead merges; helpers finish each repo in its own worktree from one written brief.
- **Preconditions**: Wave 2 passed. `migrate_to_plugin.py` exits 0 in the worktree. No live session sits in the checkout.

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 3a. Finish the branch | The repo's owner, who reads its documents tomorrow | The reviewer's sorting of its edits | No living document names a deleted file; its own suite, cut off from the network, has no test that got worse |
| 3b. Merge | The repo is usable in the morning | The recipe in section 4 | One merge commit with a `Claim-Style-Delivered:` date. Any refusal by git stops that repo |
| 3c. Install and look | Whether the merge holds | The real checkout, script run a second time | The install record names the repo's path, the old agent memory is under the new name, and one session states a rule |

- **Left on a branch or left alone, with the reason in the ledger**: a repo with no commit; a stale second clone; a repo with a large uncommitted change; one whose own gate reserves `.claude/` for its lead; one that takes changes to `main` by pull request only; one whose copy here has diverged from its remote and whose notes say to ask first; and two whose finishing work was stopped by the model's safeguards.
- **Exit criterion**: every repo is migrated, or has a reason in the ledger.
- **Checkpoint**: the ledger, one row per repo with its before and after. Owner: the session lead.

### Wave 4: Shrink the Hub

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 4a. Outgoing updates | The next person to publish doctrine | The 2026-12-23 review of all entries and drafts | Each has a disposition, and drafts that no longer apply are marked |
| 4b. The protocol | Same | `docs/propagation-protocol.md` | Says how doctrine travels now, and what the old channel is still for |
| 4c. Retire what the plugin replaces | Less to maintain | After Wave 3 | A script goes only if nothing still needs it, the other machines included |
| 4d. Bring every repo to the last push | No repo is left on an earlier commit | After 4a to 4c are pushed | Each install record equals this hub's `main` |

- **Team**: the session lead. **Exit criterion**: all four done, or filed in `docs/tasks.md` with a reason.
- **Checkpoint**: the session doc. Owner: the session lead.

### Coordinating Instructions

- **Stop and leave it for the lead** when: a repo's suite fails in a way the change caused and the fix is not obvious; a step would change source code, data, or a running service; `/pcc` check 7 prints a line it did not print before, or any line at all in this hub; a repo has a live session writing in it; a finding invalidates a wave's precondition.
- **Branches**: if Wave 2 shows the design does not hold, stop there, revert that one repo, and report.
- **Standing constraints**: no push but the hub's. No network from a sibling's tests. No hardware tests. Work in worktrees outside the projects folder.


### Result

| Measure, over the fifteen repos moved | Before | After |
|---|---|---|
| Workflow files under `.claude/`, less agent memory and `lake-conventions` | 815 | 170 |
| Bytes of the task list a session start reads | 326,085 | 114,665 |
| Repos holding an unread doctrine notice | 14 | 0 |

A repo's own rules went from inside 107 edited copies to its `.claude/project/` notes, its `CLAUDE.md`, or files of its own. Task 4d runs after the push that carries this line.

---

## 4. Sustainment

- **Changed 2026-12-25** (CONOP ARMORY Status Log): a machine installs the plugin once, for every repo (`README.md`, "Set Up a Machine"). The next line is how it was on 2026-12-24.
- Each clone installs the plugin once: `claude plugin marketplace add jhutchison0/tacsop --scope project`, then `claude plugin install sop@tacsop --scope project`. The other machines owe this after they pull.
- The hooks need `jq`.
- **Merge, per repo.** The hub's own delivery mark is modified in 11 checkouts and the branch deletes it, so git refuses the merge until that one file is put back. Any other refusal stops that repo: no stash, no `checkout .`, no `reset`.

  ```bash
  cp .claude/doctrine-delivered <ledger folder>/<repo>.mark && git restore .claude/doctrine-delivered
  git merge --no-ff topic/sop-plugin
  ```

- **Undo, per repo.** Once a task list has been edited, a plain revert conflicts. This one keeps the lists and the notes. The first line matters: without it an uncommitted task is lost.

  ```bash
  git diff --quiet HEAD || { echo "uncommitted changes: commit them first"; exit 1; }
  if ! git revert -m 1 --no-edit <merge>; then
    git rev-parse -q --verify REVERT_HEAD >/dev/null || exit 1
    git restore --source=HEAD --staged --worktree -- docs .claude/project
    git -c core.editor=true revert --continue
  fi
  claude plugin uninstall sop@tacsop --scope project    # second, never first
  ```

  **Since 2026-12-25** each migrated repo has a later commit, "Take the sop plugin from the machine, not from this clone". Revert that one first, and leave out the last line above: the repo has no install of its own to remove.

  To try again afterwards, revert the revert, then merge. A plain second merge leaves the plugin off and says nothing.

---

## 5. Command & Signal

- **Decision authority**: the session lead decides within this order until morning. The lead's rulings above are not reopened.
- **Reporting**: reviews to `docs/reviews/`; private detail to the ledger; the outcome to the session doc.
- **MOE 1 changes with the pilot**: read per repo as files in `.claude/{skills,commands,agents,hooks}` that shadow a shipped one, plus lines in `.claude/project/`. The 30 days run from each repo's merge.
