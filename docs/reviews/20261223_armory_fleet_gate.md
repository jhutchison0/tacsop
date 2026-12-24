# Review: Gate on the Fleet Migration Branch

**Author**: code-reviewer
**Date**: 2026-12-23, finished 2026-12-24
**Type**: Code review
**Reviewed**: `git diff main...HEAD` on `topic/armory-fleet`, at `60e2986`. The branch moved from `15bdf39` during the review, and I read each new commit. Every finding was checked at the newest version of the file it names.
**Read beside**: [the outgoing-updates review](20261223_outgoing_updates_review.md) and [the order review](20261223_fleet_migration_order_review.md). Their findings are not repeated.

## Verdict

**GO-WITH-FIXES: 1 Critical, 12 Warning, 6 Suggestion.**

The push may go. Two fixes come before `migrate_to_plugin.py --write` runs in any real checkout: C1, which deletes a person's note, and W1, which says "nothing to do" while agent memory stays unread. The rest can follow in the next push.

**What held.** I ran both scripts with `--write` on scratch clones of 21 real repos, then compared each result with its last commit using a separate script. Nothing was lost.

- Every deleted copy matches a version in this hub's history, apart from line endings and the package name. The 12 deleted delivery marks held only hub headings.
- No line of a repo's own left any `CLAUDE.md`.
- The only setting removed was the audit hook's own entry, in 3 repos.
- Every task line is in one of the three files. Four emptied `###` headings went; their names live on in the `## From` headings.
- A dry run changed no file, and a second run had nothing to do.

`Evidence:` the comparison over 21 clones → 907 files deleted (12 of them delivery marks), 249 files and sections kept and named; 202 parked and 496 completed items in 18 lists; 0 lines of the repo's own lost from `CLAUDE.md`; 0 open items in a completed file.
`Evidence:` the suite in a scratch clone at `60e2986` → `1309 passed, 1 skipped`; with `CI=true` at `7f403d3` → `1307 passed, 1 skipped`.
`Evidence:` `/pcc` check 7's block in this repo → no output. Added lines that name one of the 21 repos → 0.

---

## Critical

### C1. A note written on the notice's header lines is deleted, unnamed, and git cannot bring it back

`scripts/migrate_to_plugin.py`, `NOTICE_HEADER` and `_plan_notices`. The lines above the first entry are compared by how they start, not whole. A line such as `**Action**: Review changes ... command files. LEAD: skip the lake step until March` starts correctly, so the script calls the file hub text and deletes it. A note after `---` goes the same way. No notice is tracked by git in any consumer (the outgoing review counted 22), so the line is gone.

A note anywhere below the header is safe: the script kept the file and named the entry.

`Evidence:` a notice with that note, `--write` → `delete .claude/upstream-update.md`, exit 0, file gone. The same with `--- decided 2026-12-01: we refuse this one`.

**Fix**: match each line whole. The writer has only ever used these lines.

```python
NOTICE_HEADER = re.compile(
    r"# Upstream Doctrine Update"
    r"|\*\*Source\*\*: \[(tacsop|utils)\]\([^)]*\) — shared workflow template"
    r"|\*\*Action\*\*: Review changes below and selectively merge into your project's command files\."
    r"|\*\*Cleanup\*\*: Delete this file after reviewing\."
    r"|---"
)
# in _plan_notices
line for line in above if line and not NOTICE_HEADER.fullmatch(line)
```

Add the two annotated notices to `test_a_notice_with_anything_else_in_it_is_kept`.
`Evidence:` with this change in a scratch clone → both files kept and the line named; the plain notice still deleted; the script's 24 tests pass.

**To learn whether any repo has such a note tonight**, run this in each real checkout. A printed line is a note. I did not read the real checkouts.

```bash
sed '/^## [0-9]/,$d' .claude/upstream-update.md | grep -v '^$' | grep -vxE '# Upstream Doctrine Update|\*\*Source\*\*: \[(tacsop|utils)\]\([^)]*\) — shared workflow template|\*\*Action\*\*: Review changes below and selectively merge into your project.s command files\.|\*\*Cleanup\*\*: Delete this file after reviewing\.|---'
```

---

## Warning

**W1. The second run says "nothing to do" while agent memory stays unread.** `_memory_copies` skips an agent when `sop-<agent>/` holds any file, and prints nothing. The order's own sequence reaches this state in two ways.

- *Tracked memory* (3 of the 21 repos). The run in the worktree copies the committed files. After the merge, the run in the real checkout finds the folder filled and passes over every untracked or newer file.
- *An agent runs first.* A plugin agent that starts before the second run writes its own `MEMORY.md`. The script then skips all the old memory.

The old files stay on disk, but the plugin agent never opens them.
`Evidence:` a repo with a committed index and one untracked lesson; worktree run, merge, second run → `nothing to do`, and `sop-proposer/` holds the old index alone.
*Fix*: when the new folder has files, print each old file that is missing there or differs: `keep .claude/agent-memory/X/: 1 file(s) not in sop-X/: new_lesson.md`. Copy by hand from that list. Until then, compare the two folders with `diff -rq` in the 3 repos.

**W2. The script writes through symlinks, outside the repo.** `_plan_copies` refuses to delete through a symlink, but `_apply` follows one for `CLAUDE.md`, `.claude/settings.json`, `.gitignore`, and agent memory. A `CLAUDE.md` that points to `AGENTS.md` is a common layout. The clean-tree check looks at the link and not its target, so it also edits a target with unsaved work.
`Evidence:` `.claude/settings.json` linked to a file outside the repo → that file rewritten, exit 0. `CLAUDE.md` linked to a modified `AGENTS.md` → edited, no refusal. No repo in tonight's set has such a link: 0 found.
*Fix*: at the top of `_check_clean`, for each name in `writes`, raise `Refusal` when `(repo / name).resolve() != repo / name`. Tested: all three layouts refuse and nothing is written.

**W3. `/pcc` check 5 reads less than it did, in two cases.**

- *In zsh, with no project notes, it reads nothing.* `.claude/project/*.md` matches no file, zsh stops the whole group, and the check ends with no `MISSING` line. zsh is the macOS default. Every seeded repo is in this state.
- *In any shell, a dead `../` link is no longer reported.* The path is now judged from its start, and only a leading `./` is taken off. `.claude/README.md` and `docs/tasks.md` are the files that write `../docs/...`.

`Evidence:` ten dead links in a scratch repo. `main`: 10 reported in bash and in zsh 5.9. This branch: 6 in bash; in zsh, `no matches found: .claude/project/*.md`, 0 reported, exit 0.
*Fix*: take the pattern out of the `cat` line and add `find .claude/project -name '*.md' -exec cat {} + 2>/dev/null; \` after it. Replace `sed 's|^\./||'` with `sed -E 's#^(\.\.?/)+##'`. Tested: 9 of 10 in both shells (the tenth path starts with a non-ASCII folder), no new line in the 21 clones, and 205 related tests pass.

**W4. `/pcc` check 7 skips the commits in zsh when two or more are unpushed.** This is on `main` already; the plugin now carries it to every repo. zsh does not split `$revs`, so git gets several hashes as one name. The private-term check then reads the index only. It prints `fatal:` lines and no `FAIL`.
`Evidence:` a term added in one commit and removed in the next → bash: `FAIL private term in: b`; zsh: no `FAIL` line.
*Fix*: write `$(echo "$revs")` for `$revs` in the three loops. Tested in both shells. In its own `[gate]` commit.
UNVERIFIED: whether Claude Code on a Mac hands these blocks to zsh. No Mac here.

**W5. The audit hook goes quiet for `src/<package>/**/tests/`, and a repo cannot name the path back.** `main` skipped only the top `tests/` folder. The branch skips every one, and tests that first, before `audit-paths`. One repo keeps eight scripts there, and none of the eight has a test. No commit message says so. In every other respect the hook held: over the 21 clones all runs exited 0 with no stderr, and the other 16 `MISSING_TEST` lines that went are files with a real partner.
`Evidence:` both hooks over every `src/` file in the clones → `MISSING_TEST` 80 on `main`, 56 here; 8 of the 24 are this folder. `src/pkg/tests/*.py` in `audit-paths` → still no line.
*Fix*: three lines in this order. Tested: the eight come back and the hook's own tests pass.

```bash
    /tests/*) exit 0 ;;
    */src/*/*.py) ;;
    */tests/*) exit 0 ;;
```

**W6. `scripts/owed.sh` is wrong outside a repo's root.** With no git it prints four `fatal:` lines and three debts that do not apply. In a subfolder it misses copies, kernels, and the notice, and calls a tracked `settings.json` untracked.
`Evidence:` a repo that holds a copied command: from the root, `OWED copies`; from a subfolder, no such line.
*Fix*: before the first check, `top=$(git rev-parse --show-toplevel 2>/dev/null) && cd "$top" || exit 0`. Tested: silent with no git, right from a subfolder, and its tests pass.

**W7. `/session-start` Step 1.5 says there is no machine module when there is one.** With no `.venv/bin/python` the block prints `(no machine module under src/)`. That is every Windows checkout and every clone with no venv yet, and the command then tells the agent to go on. `test_a_repo_with_no_venv_still_names_the_host` pins the false line.
`Evidence:` a clone of this hub with no venv → `(no machine module under src/)`; `src/myproject/utils/machine.py` is there.
*Fix*: tested in that clone.

```bash
m=$(git grep -lE 'gethostname|platform\.node' -- ':(glob)src/**/machine.py' | head -1)
py=.venv/bin/python; [ -x "$py" ] || py=.venv/Scripts/python.exe
if [ -z "$m" ]; then echo "$(hostname) (no machine module under src/)"
elif [ ! -x "$py" ]; then echo "$(hostname) (no venv here, so $m did not run)"
else PYTHONPATH=src "$py" -m "$(echo "$m" | sed 's|^src/||; s|\.py$||; s|/|.|g')"; fi
```

The `git grep` also stops the step from running some other `machine.py`, such as a state machine or a device driver. All 13 modules in the clones still match.

**W8. `scripts/split_tasks.py` moves open work into the completed file and does not say so.** An open item indented under a finished one goes with it, and so does an open item under `## Completed`. `/session-start` is told not to read that file. The text is safe, but the task drops out of sight.
`Evidence:` `- [x] Parent done` with `  - [ ] [P1] child still open` below → the child is in `tasks-completed.md`; output `0 parked, 1 completed`. None of tonight's 18 lists has one.
*Fix*: print each open line that lands in the completed file, `open item moved: ...`, on the dry run too. `test_item_takes_its_continuation_lines_with_it` pins the move, so naming it is the smaller change. Not tested.

**W9. A hook that runs the audit and something else loses both, unnamed.** `_without_audit_hook` drops any command that contains the script's name. `bash .../post-tool-shift-left-audit.sh; ruff format .` goes whole. The output says only `write .claude/settings.json: sop plugin on`, even for the plain hook.
`Evidence:` that command with `--write` → the entry is gone, exit 0. None of the 21 repos chains it.
*Fix*: print each command removed, and refuse when it holds `;`, `&`, or `|`. The refusal is tested; the script's tests pass.

**W10. Five of ten planted faults pass the tests.** I asked for six and planted ten, one at a time, in scratch clones, against the 651 related tests.

| Planted fault | Result |
|---|---|
| Agent memory in a subfolder is not copied | **passes** |
| `tasks.md` is written first, so a crash loses text | **passes** |
| `owed.sh`: one declined name silences any check whose name is part of the line | **passes** |
| A `CLAUDE.md` with an open fence is skipped without a word | **passes** |
| Hub history is read from the current branch only | **passes** |
| The task splitter writes despite a lost line | caught |
| Only the first path is checked for unsaved changes | caught |
| `audit-paths` with Windows line endings | caught |
| `audit-paths` is not a gate surface | caught |
| `owed.sh` exits 1 | caught |

*Fix*: one test for each of the first four. The fifth only makes the script keep more.

**W11. Claims in the commits and the order carry no evidence, and one does not hold.** No commit message on the branch has an `Evidence:` or `UNVERIFIED` line. Those a reader will act on: "none of the 74 held across the fleet matched the hub" (`ec01e1e`) and "five consumers keep some there" (`15520af`). The order's M7 repeats the second: "five repos keep code outside `src/`".
`Evidence:` the `audit-paths` files in the migration worktrees → 9 repos have one, and in 7 a pattern outside `src/` matches a tracked Python file.
*Fix*: correct M7. Leave the commit messages; they are records.

**W12. The new lesson step asks for the name it forbids.** `/session-end` Step 5.5 (`60e2986`) says never to write a private name, because this public hub collects the lines. Its template then asks for `origin: <repo>/docs/sessions/...`, and a repo's own name can be private.
*Fix*: `origin: docs/sessions/<this-session-doc>.md`. The hub knows which repo it read the file in.

---

## Suggestion

- **S1. A wrong pattern in `audit-paths` is silent.** `*/scripts/*.py`, `/scripts/*.py`, `./scripts/*.py`, and a trailing space all match nothing. The first is how the old hook spelled it. Two patterns already written match no file. Let `owed.sh` print a pattern that matches no tracked file.
- **S2. A file that is not UTF-8 ends in a traceback and exit 1**, in both scripts. Nothing is written, but exit 1 also means "a copy remains". Catch `UnicodeDecodeError` as a refusal, exit 2.
- **S3. A repeated key in `settings.json` loses its first value.** JSON keeps the last one, and the rewrite makes that final. Refuse duplicates with `object_pairs_hook`.
- **S4. Say when the repo is on a detached HEAD.** The script runs there without a word, and a commit made next lands on no branch.
- **S5. Check 5's directory pass says "Same surfaces", and it is not.** It reads neither the project notes nor the repo's own top folders. Reuse `$tops`, or change the comment. Write `LC_ALL=C tr` in the file pass: BSD `tr` stops at a byte that is not valid UTF-8. UNVERIFIED on macOS: no Mac here.
- **S6. `owed.sh` skips file names git quotes.** `git ls-files` prints a non-ASCII name in quotes, so `grep` never opens it. Use `git -c core.quotePath=false ls-files`. A tracked file that was deleted prints a `grep` error; add `-s`.

---

## What Was Attacked and Held

- **`migrate_to_plugin.py`**: a repo's own lines in a kernel section, below a `###` heading or after a rule, are kept and named. Settings with comments, nulls, no `hooks` key, or no content are refused with nothing written. Windows line endings and a byte-order mark survive. A worktree, a second run, and a dry run behave as the docstring says.
- **`split_tasks.py`**: Windows and mixed line endings, no final newline, a fence after an item, `*` and numbered bullets (left in place), and a list split once already.
- **The audit hook**: `$(...)` and backquotes in `audit-paths` do not run. A folder, a pipe, or an unreadable file in its place, broken patterns, empty input, and quotes and spaces in names all exit 0. One hostile extended pattern ran until I stopped it at 10 seconds, which is also the plugin's limit for the hook.
- **`owed.sh`**: from an exported copy in a folder with a space in its path, it works and exits 0 everywhere. It took 37 to 109 ms in the 21 clones and 6.8 s with 10,000 Python files under `src/`.
- **`/pcc` checks 2 and 6 and Step 3.6**: the same result in bash and zsh for 6 and 3.6. Check 2 is one command.
- **The README's new-repo block**: after its two removal lines, `847 passed`.

## Not Checked

- UNVERIFIED: macOS and Windows themselves. zsh 5.9 ran on Linux with GNU tools.
- UNVERIFIED: a live session on the plugin. Model sessions were ruled out; Wave 2b covers it.
- The real checkouts. The clones hold committed files only, so no real notice and no untracked memory was seen.
