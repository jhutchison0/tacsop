# OPORD ARMORY: Move the Fleet Onto the Plugin

**Status**: Active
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
| Copies edited in the repo, per repo | 0 to 15 |
| Repos with an unread doctrine notice | 21, the largest 126,617 bytes |
| Repos whose task list is split | 0 of 21 that keep one |
| Largest task list | 70,216 bytes |

**What the measuring found that the CONOP does not say**

1. **The shipped commands assume a seeded repo.** `/sop:session-start` runs `<package>.utils.machine`. Few of the repos have that module at that path.
2. **Agent memory would be lost.** A plugin agent reads `.claude/agent-memory/sop-<agent>/`. A copied agent wrote to `.claude/agent-memory/<agent>/`. Seen live with a probe plugin; the old folder is not read, and nothing says so.
3. **The hub would lose sight of every migrated repo.** `propagate_doctrine.py` finds repos by `.claude/commands/`, which a migrated repo no longer has.
4. **The plugin can carry the doctrine notes itself.** `${CLAUDE_PLUGIN_ROOT}` resolves inside a command and an agent (probed live), and the install holds the whole hub, `docs/doctrine-updates.md` included.
5. **Short command names stop working.** `/session-start` is `/sop:session-start` in a migrated repo.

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

- **M1. Project notes.** Each shared command and agent first reads `.claude/project/<its name>.md` if the repo has one. The notes add to the shared steps and win where the two differ. A repo's own commands, agents, and skills stay where they are, under names the plugin does not use.
- **M2. Doctrine notes are pulled.** `docs/doctrine-updates.md` travels in the plugin. `/sop:session-start` prints each heading there that the repo's `.claude/doctrine-delivered` does not hold. An entry is written only when a person must do something in the repo that a plugin update cannot. A person adds the heading to the file when it is done.
- **M3. One script does the mechanical part.** `scripts/migrate_to_plugin.py <repo>` removes copies, edits `.claude/settings.json`, takes the four kernels out of `CLAUDE.md`, and splits `docs/tasks.md`. It deletes a file only when the hub's own history holds that content, or when the caller has already sorted it. It never commits.
- **M4. The task split moves lines and rewrites none.** Finished items go to `docs/tasks-completed.md`, open P3 items to `docs/tasks-parked.md`. The script counts every line before and after, and refuses to write if one is lost.
- **M5. Agent memory is copied**, not moved, because most of it is untracked and a revert could not bring it back.
- **M6. What stays a copy**: `lake-conventions` where a repo uses it, the format documents the commands read, and `src/` utilities.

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
| 1b. `/session-start` in any repo | Every repo can start a session | Same branch | Runs to Step 5 in a repo with no machine module, no gap register, and no parked file, and prints no error |
| 1c. Pull the notes (M2) | A repo learns what it must do by hand | Same branch | The step prints an entry missing from the mark, nothing when none is missing, and nothing in this hub |
| 1d. Two skills join | Closes the copy channel for them | F4 | The marketplace test's list holds twelve; `test_shipped_text.py` passes on both |
| 1e. The script (M3 to M5) | Migrations here and on the other machines | `python-prototyper`, test-first | Dry run writes nothing; a second run changes nothing; an edited copy is kept and named unless already sorted; a lost task line stops it |

- **Exit criterion**: suite green with and without `CI=true`, one `code-reviewer` GO, pushed.
- **Checkpoint**: the pushed merge commit. Owner: the session lead.

### Wave 2: One Repo, Live

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 2a. Migrate one repo | Shows whether the design holds | A consumer with edited commands, tests that pin workflow files, and no unsaved work | Its suite gives the same result as before, less the tests that only held copies |
| 2b. Use it | Whether to go on | `claude -p` in the merged checkout | The model states Claim Style rule 4 with no file opened; `/sop:session-start` reaches Step 5 and applies the project notes; an agent reads its old memory |

- **Exit criterion**: all three seen, and the fixes they call for are pushed.
- **Checkpoint**: the merge commit in that repo. Owner: the session lead.

### Wave 3: The Rest

- Each repo gets: the reviewer's sorting of its edits, the script, a pass over the documents and tests that name removed files, its own suite before and after, the merge, the install, and one live check.
- **Left out of the merge, and why**: one repo with no commit yet, one stale second clone of a repo that is migrated, and one repo with uncommitted work, whose change waits on its branch.
- **Exit criterion**: every repo is migrated, or has a reason in the ledger.
- **Checkpoint**: the ledger, one row per repo with its before and after. Owner: the session lead.

### Wave 4: Shrink the Hub

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 4a. Outgoing updates | The next person to publish doctrine | The 2026-12-23 review of all entries and drafts | Each has a disposition, and drafts that no longer apply are marked |
| 4b. The protocol | Same | `docs/propagation-protocol.md` | Says how doctrine travels now, and what the old channel is still for |
| 4c. Retire what the plugin replaces | Less to maintain | After Wave 3 | A script goes only if nothing still needs it, the other machines included |

- **Checkpoint**: the session doc. Owner: the session lead.

### Coordinating Instructions

- **Stop and leave it for the lead** when: a repo's suite fails in a way the change caused and the fix is not obvious; a step would change source code, data, or a running service; `/pcc` check 7 prints a line; a repo has a live session writing in it.
- **Branches**: if Wave 2 shows the design does not hold, stop there, revert that one repo, and report.
- **Standing constraints**: no push but the hub's. No network from a sibling's tests. No hardware tests. Work in worktrees outside the projects folder.

---

## 4. Sustainment

- Each clone installs the plugin once: `claude plugin marketplace add jhutchison0/tacsop --scope project`, then `claude plugin install sop@tacsop --scope project`. The other machines owe this after they pull.
- The hooks need `jq`.
- **Undo, per repo**: `git revert -m 1 <merge>`, then `claude plugin uninstall sop@tacsop --scope project`.

---

## 5. Command & Signal

- **Decision authority**: the session lead decides within this order until morning. The lead's rulings above are not reopened.
- **Reporting**: reviews to `docs/reviews/`; private detail to the ledger; the outcome to the session doc.
- **MOE 1 changes with the pilot**: read per repo as files in `.claude/{skills,commands,agents,hooks}` that shadow a shipped one, plus lines in `.claude/project/`. The 30 days run from each repo's merge.
