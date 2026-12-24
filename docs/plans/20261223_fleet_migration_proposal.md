# Proposal: A Smaller Shape for the Fleet Migration

**Author**: proposer
**Date**: 2026-12-23
**Answers**: [opord_armory_fleet_migration.md](opord_armory_fleet_migration.md), read with `topic/armory-fleet` at `92a533d`
**Closed and not reopened**: the lead's rulings F1 to F4

## Problem

The order is sound, and it carries more than it needs. It installs the plugin once per clone, rebuilds the delivery mark inside the plugin, and leaves in place the largest file a session reads. Eight changes make it smaller. The first two matter most.

| Rank | Change | What it buys |
|---|---|---|
| 1 | Install once per machine at user scope, turned off by default; each repo's settings turn it on | One install and one update per machine, not one per clone. Other machines do not lose the workflow in silence |
| 2 | Delete the unread `.claude/upstream-update.md` when a repo migrates | 42% of what `/session-start` reads, against 13% for the task split |
| 3 | Replace M2's mark with a short script of checks | No false notices on day one, where M2 prints 46 |
| 4 | Read the format documents from the plugin | 74 copies go, none of them current |
| 5 | Delete `adopt_doctrine.py` now and `propagate_doctrine.py` after Wave 3 | 2,066 lines of script and test |
| 6 | Keep project notes for the six commands, drop them for the four agents | One home for what an agent must know |
| 7 | Scripts print by default and write on `--write`; no "already sorted" input | A script with no memory, which doubles as the check |
| 8 | Split the eleven large task lists first | 91% of the split's saving |

## What Was Measured

Tonight, read-only, over the 23 repos. Token figures are estimates at 4 bytes a token.

| Measure | Value |
|---|---|
| Bytes `/session-start` reads (`CLAUDE.md`, `project.yaml`, tasks, notice, gaps, newest session doc) | 2,207,316 |
| Of those, unread notices | 936,722 in 22 repos |
| Of those, finished and P3 task lines (est., by a simple parse) | 290,208 |
| Lines in repo copies that no hub version ever held | 4,575 lines, 326,680 bytes |
| Edited copies that differ from a hub version only by the package name | 20 of 198 |
| Format-document copies: current, older, edited | 0, 63, 11 |
| `lake-conventions` copies: current, stale | 0, 13 |

The plugin was probed on Claude Code 2.1.355 with a throwaway home, a local stand-in for GitHub, and a stub for the model. The VS Code extension was not probed: UNVERIFIED.

| Probe | Result |
|---|---|
| A second clone whose settings enable the plugin, not installed there | Loads nothing, while `claude plugin list` there says `enabled` |
| A git worktree of a repo with a project-scope install | Loads it |
| One user-scope install, then `disable --scope user` | Loads in the second clone; stays off in a folder that does not enable it |
| One `claude plugin update --scope user` after a new hub commit | The second clone gets it; the project-scope install stays on the old commit |
| `/pcc` typed in a terminal, then Enter | The suggestion list runs `/sop:pcc` |
| `/task add ...` typed the same way | `Unknown command: /task. Did you mean /tasks?` |

## Approaches Considered

- **A. The order as written.** It works. It costs an install and an update per clone, a second marking system, and a push channel kept for machines that should migrate instead. Risk: low to medium.
- **B. The order, less what it can drop.** The eight changes above. Risk: low, because each removes a step.
- **C. Load the plugin from the hub's own checkout (bold).** Add the marketplace from a local path. By its documentation, Claude Code then loads the plugin in place, with no install, update, or push (not probed). Rejected: a half-finished edit in the hub would be live in every repo at its next session. Risk: high.

**Recommendation**: B.

## 1. Project Notes (M1)

**Keep `.claude/project/<name>.md` for the six commands. Drop it for the four agents.**

| Home | What a session pays | Drift |
|---|---|---|
| `CLAUDE.md` | Every line, every session, every subagent: about 3,000 tokens on average and 10,600 at worst if every command and agent edit moved there | Least. It is read daily, and `/pcc` check 5 scans it for dead paths |
| `config/project.yaml` | The same at `/session-start` | `/pcc` and the agents do not read it, so its rules would not reach them |
| A local command with the same name | A line in the command list, plus the shared body | Worst. The rule applies to `/pcc` and not to `/sop:pcc`. It cannot call `/session-end`, which only a user may start |
| `.claude/project/<name>.md` | Only when that command runs: start, end, and `/pcc` together average 1,070 tokens before sorting | Middling. Nothing scans it today |

An agent already loads the repo's `CLAUDE.md`, and `code-reviewer` opens with `docs/design/pillars.md`. In the six repos I sampled, the agent edits mostly restate pillars and module maps. Of 77 agent copies, none asks for a tool the plugin's agent lacks, and one names another model. So review rules go to `pillars.md`, and paths and test commands go to `CLAUDE.md`. Two rules keep notes from becoming copies again. A line belongs in a note only if it names something that repo alone has. `/pcc` check 5 also scans `.claude/project/*.md`, in its own `[gate]` commit.

**What would change my mind**: a repo whose `CLAUDE.md` would pass 200 lines after the move. Give that agent a note.

## 2. Doctrine Notes (M2)

**Ship one script of checks, `scripts/owed.sh`, and no mark.** Each hand step is one test that prints a line while the repo still owes it.

M2 as drafted prints two headings in all 23 repos, because every mark lacks the same two notebook entries. Eleven repos hold that notebook module, and the entries' own Detect commands find none that owes the fix. A mark records what someone said they did. A check reads what is there.

```bash
owed="${CLAUDE_PLUGIN_ROOT}/scripts/owed.sh"; [ -f "$owed" ] && bash "$owed"
```

In the hub the variable is empty, so nothing prints. The first check is one `diff -rq` of a repo's `lake-conventions` against the plugin's copy, which gives F4's exception a channel with no push. Freeze `docs/doctrine-updates.md` as history. `CHANGELOG.md` already records what changed, so no new file is needed. This replaces `propagate_doctrine.py` for a migrated repo. For the rest, the migration is the delivery.

**What would change my mind**: a hand step no command can detect. Give that one step a dated mark.

## 3. The Scripts (M3 to M5)

**Two scripts, each `<repo> [--write]`.** The branch already has `split_tasks.py` apart, and that is right. The split needs no plugin, and its proof is a line count. The removal's proof is hub history.

- **Drop "unless already sorted".** The person who sorts an edited file deletes it. The script then exits 1 while any shadowing copy remains, which is also the reading for MOE 1.
- **Undo the package name before comparing.** That clears 20 files nobody needs to sort.
- **Run it twice.** No notice is tracked by git, and most agent memory is not either, so a worktree holds neither and a merge moves neither. The second run, in the real checkout, deletes the notice and copies the memory. Every other machine owes that run too.
- **Refuse**: a dirty tree or one with no commit; this hub; a repo in `propagation.exclude`; settings that do not parse. **Keep and name**: a file or notice line the hub never held, and an edited kernel section (17 across the fleet). **Never**: commit, install, or touch `src/` or `tests/`.
- **Order the split by size.** Eleven lists hold 91% of the saving. The other ten would move under 5 KB each and gain two files. The lead asked for the split, so the lead rules on those.
- **Delete both when the last machine is done.** `split_tasks.py` is at 336 lines for one use. Let it grow no further.

**What would change my mind**: a repo that needs the split and will never take the plugin's commands.

## 4. Formats and the Other Copies (M6)

**Yes, read the four formats from the plugin.** Use one wording everywhere: "`docs/plans/CONOP-FORMAT.md` in this repo if it exists, else `${CLAUDE_PLUGIN_ROOT}/docs/plans/CONOP-FORMAT.md`". The first half serves the hub, unmigrated repos, and the 11 edited copies.

Delete unedited `.claude/teams/` files and every `SKILLS_FRAMEWORK.md`. No shipped command, agent, or skill reads either, and seeded repos never had them. Keep a repo's `.claude/README.md` only where it lists agents of its own.

What breaks:
- **Links and tests.** 259 files in 20 repos, outside session docs, plans, and reviews, name a removed format or `.claude/` path. In 16 repos a test does. `/pcc` check 5 finds the ones in living docs.
- **Manual mode asks before the read.** The seed's one `Read(~/.claude/plugins/cache/tacsop/sop/**)` rule covers it, so the migration script writes the same rule.
- **The full path dies.** It changes with each update, and old versions are swept after 14 days. Never write it into a repo's document.

**What would change my mind**: a repo whose readers need the format on GitHub. It keeps a copy, and the first half of the wording honors it.

## 5. What the Hub Can Delete

The shipped commands reach only migrated repos, so they need not serve the old channel.

| Item | When | Why it is safe |
|---|---|---|
| `adopt_doctrine.py` and its test (1,006 lines) | Wave 1 | It installs copies. The tag `sop-pilot-1` keeps it for a rollback |
| `/session-start` Step 3.6, the notice check | Wave 1 | Unmigrated repos run their own copy of the command |
| `propagate_doctrine.py` and its test (1,060 lines) | After Wave 3 | The other machines need the hub pulled and the migration run, not one more notice. Same tag |
| Most of `propagation-protocol.md` (18 KB) | With it | Keep "What Counts as Doctrine" and the five questions, on one page |
| `propagation.exclude`, both migration scripts | After the last machine | The script honors the list until then |

One command replaces discovery: search each machine's `.claude/settings.json` files for `sop@tacsop`. Gaps G3, G6, G11, and G15 then need a ruling, since the hub no longer writes to anyone.

**What would change my mind**: a repo on another machine that will never migrate and still wants doctrine.

## 6. The First Morning

| Annoyance | Cheap step |
|---|---|
| Another machine pulls a migrated repo and has no commands, house style, or audit, and `plugin list` says `enabled` | Rank 1, on each machine, before any sibling repo is pushed |
| `/session-start` reads a notice of up to 126 KB that no longer applies | Rank 2 |
| 46 notices that no repo owes | Rank 3 |
| `/task add` fails | Say it at the top of the morning report: type `/sop:task` when there are arguments. The order's finding 5 is right only for that case |
| 23 local merges nobody has seen | One table in the ledger: repo, what changed, push command, undo command |

```bash
claude plugin marketplace add jhutchison0/tacsop
claude plugin install sop@tacsop --scope user && claude plugin disable sop@tacsop --scope user
```

The first step also changes Wave 3's live check. Read what a session loaded, never `claude plugin list`. Do not turn on `autoUpdate`: one bad push would reach every repo by its next session.

**What would change my mind**: a Claude Code release in which a user-level `false` beats a repo's `true`.

## Open Questions

1. Rank 1 writes a few lines to the lead's own `~/.claude/settings.json` and amends D4. D4's reason holds, since the plugin stays off where a repo has not enabled it. Does the session lead's authority cover that file, or does it wait for morning?
2. The lead approved the plugin-cache read rule for seeded repos. Section 4 extends it to migrated ones. Does that approval reach them?
3. The order counts 21 unread notices and this review counts 22. Reconcile the ledger before Wave 3.
