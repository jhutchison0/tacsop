# Review: ARMORY 1e and 1f, the New-Repo Block and the Task-List Split

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Code review

| Change | Verdict |
|---|---|
| Gate commit `b8f3ea6`, `/pcc` check 5 scans the parked list | **GO** |
| 1f, `41d5e95`, the split | **GO-WITH-FIXES** (Warning 6; Warning 7 for its count) |
| 1e, `9143372`, the block, its test, the guide | **GO-WITH-FIXES**. Critical 1 must be fixed before the merge |
| Wave 1 exit criterion, as amended | **Met on this branch**, on Linux with bash. Repeat it after Critical 1 is fixed, because the block changes, and again on `main` |

The block works when every line succeeds: three names gave a green suite. When the clone fails, the rest of the block runs in the folder the reader started from. It deletes that folder's `.git` and edits every repo below it.

Reviewed: the three newest commits on `topic/armory-bootstrap`, parent `5933614`, against the 1e and 1f rows of `docs/plans/conop_armory_template_fixes_and_pull_channel.md` and its 2026-12-22 Status Log entries. Every run used a local clone in place of the GitHub URL. Nothing in the worktree changed except this file.

## The Standards

| Standard | Result | Evidence |
|---|---|---|
| 1e: the block runs unedited in an empty directory, suite green | Met | `my_new_project`, `Falcon2` and `zk`: each `673 passed, 3 skipped`, exit 0. The three skips are pandas tests |
| 1e: the package imports from outside its repo | Met | From `/`, the new `.venv` prints `.../my_new_project/src/my_new_project/utils/machine.py` |
| 1e: the hook is byte-identical to the hub's | Met | `cmp` prints nothing; mode `100755` |
| 1e: an untested file logs `MISSING_TEST` | Met, by payload | A PostToolUse payload for a new `utils/newthing.py` wrote `MISSING_TEST file=.../newthing.py`. No live Claude Code edit was made |
| 1e: records cleared, suite passes, check 5 clean | Met | Both check 5 passes print nothing in the new repo. A second clone of it also gives `673 passed, 3 skipped` |
| 1e: guide Steps 1 to 4 point to the block, no pip, formats kept | Met | Read, and followed to Step 9 |
| 1e: no passage tells the reader to edit the hook's path | **Not met** | The four named passages are fixed. A fifth, line 274, is not (Warning 4) |
| 1f: `docs/tasks.md` under 60,000 bytes | Met | 112,278 to 53,828; 54,071 after 1e |
| 1f: no task lost, changed or duplicated | Met | Line multisets compared across the three files: 0 lost, 0 altered, 7 added, all headings or pointers. Open 86 = 45 + 41. Done 105 = 105. Order kept. 1e's edit to one task line is a pure insertion |
| 1f: suite and check 5 clean | Met | `suite8.sh` on a clone of the branch: `TOTAL passed=775 failed=0 skipped=0 errors=0`. Check 5 prints nothing |
| Gate change alone in its commit | Met | `b8f3ea6` touches `pcc.md` only; neither other commit touches a gate file |
| Gate change does what it says | Met | The new test on the old `pcc.md`: `1 failed, 3 passed`. On the new one: `4 passed`. In a repo with one task file, old and new print the same line |

## Critical

### 1. A failed clone sends the block into the reader's own folder

**Where**: `README.md` lines 27 to 47.

**Issue**: `git clone ... && cd "$NEW"` guards only the `cd`. When the clone fails, the next line is `rm -rf .git` in the current directory. Line 43 then runs `sed -i` on every file below it. The clone fails when the network is down, when the name is empty, and when the folder already exists. The last is what a reader meets on a second try from the same place.

**Evidence**: a stand-in projects folder with its own `.git`, a `README.md`, a `.env` that nothing ignores, and a sibling repo that contains the word `myproject`. The block went to `bash` on stdin, which runs each line whatever the last one did, as a paste does.

| Case | What was left in the parent folder |
|---|---|
| Folder already exists | `.git` replaced by a new one with a single commit. `README.md` overwritten. `docs/plans/mine.md` and `docs/sessions/s.md` deleted. The sibling's `import myproject` became `import my_new_project`. `.env` committed |
| Clone cannot reach the host | The same |
| Name left empty | The same, and the sibling's line became `import ` |
| Clone fails while the reader stands in a checkout of this template | History replaced, remote gone, tracked files 292 before and 159 after |

`set -e` does not help the block as written. Bash ignores a failure in an `&&` list unless it is the last command. Under `bash -euo pipefail` with an unreachable host, the parent's `.git` was still deleted.

**Fix**: chain the whole block to the clone, and stop at the first failure. This version was run, not only written:

```bash
NEW=my_new_project
[[ "$NEW" =~ ^[A-Za-z][A-Za-z0-9_]*[A-Za-z0-9]$ ]] && git clone https://github.com/jhutchison0/tacsop "$NEW" && cd "$NEW" && (
set -e
rm -rf .git
# ... the existing lines, with the comments moved out of the block ...
sed -i.bak '/^| G[0-9]/d' docs/gaps.md
grep -rIl myproject . | xargs sed -i.bak "s/myproject/$NEW/g"
find . -name '*.bak' -delete
# ... git init, uv venv, uv pip install, pytest ...
)
```

Do not add `|| echo "stopped"` after the closing parenthesis: the group would no longer be last in the list, and its `set -e` would stop working.

Results in interactive bash and zsh: a good name ends `673 passed, 3 skipped` in both. An unreachable clone, an empty name and a hyphenated name leave the parent unchanged in both. In bash, so do a taken folder and `_lead`, and a broken install stops before `pytest`.

The name check covers a second problem. "A valid Python identifier" is too loose, because the name is also the distribution name. `_lead` commits a repo that cannot install (`Not a valid package or extra name: "_lead"`). `my-new-project` ends in 15 collection errors. Say in the text above the block: letters, digits and underscores, starting with a letter and ending with a letter or digit.

Add one sentence for a failed install, since the repo is already committed by then: "If the install fails, run the last three lines again, with `uv venv --clear`." Without `--clear`, `uv venv` exits 2 on the existing `.venv`. With it, the rerun ended green.

The test that holds this fix:

```python
def test_a_taken_name_leaves_the_parent_folder_alone(tmp_path):
    (tmp_path / NAME).mkdir()
    (tmp_path / NAME / "x").write_text("x")
    (tmp_path / "sibling.py").write_text("import myproject\n")
    (tmp_path / "README.md").write_text("mine\n")
    subprocess.run(["git", "init", "-q", "."], cwd=tmp_path, check=True)
    result = subprocess.run(["bash", "-c", _files_part()], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode != 0
    assert (tmp_path / ".git").is_dir()
    assert (tmp_path / "README.md").read_text() == "mine\n"
    assert (tmp_path / "sibling.py").read_text() == "import myproject\n"
```

It fails on the shipped block and passes on the fixed one. `_files_part()` must close the group: `block.split("uv venv", 1)[0] + ")\n"`. Drop `-euo pipefail` from the fixture, because a reader's shell has neither.

## Warning

### 1. The block does not run in a default zsh, the macOS shell

**Where**: `README.md` lines 26, 31 and 45. The guide offers `brew install jq`, so macOS readers are expected.

**Issue**: interactive zsh does not treat `#` as a comment unless `INTERACTIVE_COMMENTS` is set. Line 26 fails and leaves `NEW` empty. The apostrophe in line 31's "repo's" opens a quote that swallows the rest.

**Evidence**: zsh 5.8.1 on a pseudo-terminal. Line by line: `zsh: command not found: #`, then `could not create work tree dir ''`, and the parent's `.git` was gone. As one bracketed paste, nothing ran and the shell waited at `pipe quote>`.

BSD `sed -i` also takes its next argument as a backup suffix, so lines 40 and 43 should fail on macOS. I had no macOS machine to run that on.

**Fix**: no comments inside the block, and `sed -i.bak`, both in the version above.

### 2. The new test passes on breaks that matter

**Where**: `tests/integration/test_new_repo_block.py`.

Each of the six cases does fail when the block breaks in the way it names. I broke the block 20 ways. Sixteen were caught, each by the case that names it. Four were not:

| Break | Result |
|---|---|
| Hub's gap rows kept | `6 passed` |
| Hub's changelog kept | `6 passed` |
| Notebooks and their tests kept | `6 passed` |
| `rm -rf .git` and `git init` both dropped, so the hub's history and its remote travel | `6 passed` |

The largest hole is the claim itself: nothing tests that the new repo's suite is green. I added a hub test that reads `docs/tasks-parked.md`. The hub gave `7 passed` for that test and the six, and the README block then ended `1 failed, 673 passed`. The docstring says a person runs the full block "before a release", but no checklist or doc names that step.

**Fix**: two more cases. Both pass on the fixed block, and the second takes 11 seconds:

```python
def test_the_new_history_is_its_own(new_repo):
    git = lambda *a: subprocess.run(["git", *a], cwd=new_repo, capture_output=True, text=True).stdout.strip()
    assert (git("rev-list", "--count", "HEAD"), git("remote")) == ("1", "")
    assert not (new_repo / "notebooks").exists()
    assert (new_repo / "docs" / "gaps.md").read_text(encoding="utf-8").count("\n| G") == 1


def test_the_new_suite_passes(new_repo):
    env = os.environ | {"PYTHONPATH": str(new_repo / "src")}
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                            cwd=new_repo, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout[-2000:]
```

If 11 seconds is too much for every run, name the manual step in a checklist someone reads.

### 3. The test errors where it should skip

| Checkout | Result |
|---|---|
| No git history (`git archive`, or `.git` removed) | 6 errors. The rest of that suite: `passed=767 skipped=2` |
| A consumer with its own `README.md` | 6 errors, `IndexError: list index out of range` |
| `git init` with no commit | 6 errors |
| Commit signing on, no usable key | 6 errors, `gpg failed to sign the data` |
| Shallow clone; no git identity | 6 passed |
| Dirty tree: `README.md` names an uncommitted file | 6 errors |
| Dirty tree: the hook edited but not committed | 1 failed |

The first is a bootstrap path this hub has used. The dirty-tree results come from reading the block out of the working tree and the files out of the last commit. The docstring says so, and a red run before a commit is acceptable there.

**Fix**: skip with a reason in the fixture when `git -C ROOT rev-parse HEAD` fails or `README.md` has no "Line of Effort 1" section. Set `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=commit.gpgsign`, `GIT_CONFIG_VALUE_0=false` in the fixture's environment.

### 4. The guide's section 5 still tells the reader to edit the hook

**Where**: `docs/design/from_template_to_project.md` line 274: "Keep. **Substitute the path glob** (see §4)."

**Why it matters**: section 4 now says the hook names no package, so the two contradict each other. A reader who obeys edits a gate file for nothing, and the hook stops being byte-identical. The commit message says the guide "no longer tells the reader to edit the audit hook". This line refutes it.

**Fix**: "Keep unedited. It covers any `src/<package>/` (see §4)."

### 5. The first red suite in the guide: dropping `decision_science`

**Where**: section 5, "To drop the subpackage cleanly" (line 314), which Step 4 sends the reader to.

Followed on bash from Step 2, every other step kept the suite green: 676, 666, 558, 558, 558, 558 passed. Removing any one of `geo`, `math_utils`, `parallel`, `weights`, `excel`, `slack` or `database` is also green. This recipe is not:

- As written: `ERROR tests/unit/test_from_yaml_properties.py`, `No module named 'my_new_project.decision_science'`. Collection stops.
- With that file removed too: 2 failed in `tests/unit/test_pcc_private_terms.py`, which names the deleted agent and team files.

The recipe is older than this commit. The P2 task on `docs/tasks.md` line 56 already records the second failure but not the first. Step 7 now tells the reader that a failure "comes from something you removed", so the reader will suspect their own work.

**Fix**: add `tests/unit/test_from_yaml_properties.py` to the `rm` in step 2 of the recipe, and add a step that removes the two entries at lines 242 and 258 of `test_pcc_private_terms.py`.

### 6. `/task list` and `/task brief` read a section that moved

**Where**: `.claude/commands/task.md` lines 28 to 29, 55 and 152.

**Issue**: `list` reads `docs/tasks.md` and reports "Z completed recently". In a split repo that section is now a pointer, so Z is always 0: `docs/tasks.md` holds 0 finished items and `docs/tasks-completed.md` holds 105. `brief` has the same source for "Completed this session", and `/session-end` Step 4 ends with a brief.

A consumer with one file is misdirected at the same line. The parked count has no "where the repo keeps one", so it prints `No such file or directory` and exits 2. Every other new line in the four commands carries the condition and reads correctly for that consumer.

**Fix**: "Summarize: X active, Y blocked, Z completed recently (from `docs/tasks-completed.md` where the repo keeps one). Where `docs/tasks-parked.md` exists, add its count: `grep -c ...`". Give `brief` the same source.

### 7. `CLAUDE.md` still describes the template, and nothing says so

**Where**: `README.md` line 50 and the guide's Step 5 table. Neither lists `CLAUDE.md`.

**Why it matters**: `CLAUDE.md` loads into every session. After every step of the guide, the new repo's copy still says "This is a Python project template" (line 134), heads its tree `tacsop/` (145), and describes `scripts/` as doctrine propagation (151). Line 160, changed by 1f, says P3 and finished items are in `tasks-parked.md` and `tasks-completed.md`, two files the block deletes. Check 5 misses that line because the names have no `docs/` prefix.

**Fix**: add `CLAUDE.md` to both lists. Reword the tree line so it is true in both repos: "Task list, Focus section at its head". The two extra files are named in `/task`.

### 8. Claims the re-run refutes, and one with no evidence

| Claim | Where | Re-run |
|---|---|---|
| "The whole suite passes with 751 before and 752 after" | `41d5e95` message | 768 collected at `b8f3ea6`, 769 at `41d5e95`, and 769 passed there. The commit was rebased after the message was written |
| "no longer tells the reader to edit the audit hook" | `9143372` message | Line 274 does (Warning 4) |
| "The suite passing means the rename worked" | `README.md` line 50 | With the rename limited to `*.py`, 20 files keep `myproject` and the suite still gives `673 passed` |
| "runs as written and ends green" | `9143372` message | True, but it carries no `Evidence:` line |

**Fix**: put the right figures in the merge commit message, as 1b's merge did. In the README: "A green suite means the package installs and imports by its new name."

The other claims hold: 41 of 86 open items parked, 191 item lines the same set, 86 open in both, and both byte counts.

## Suggestion

1. **`/session-end` Step 4 does not look in the parked list.** It reads `docs/tasks.md`, so a parked item finished this session stays open. Add "and `docs/tasks-parked.md` where the repo keeps one, if the session touched a P3 item". `/task` `promote`, `update`, `assign` and `block` have the same gap; one sentence under "Current tasks" covers them.
2. **Three pointers cross a file boundary now.** `docs/tasks.md` line 56 says "already parked below" and line 69 says "the P3 above"; both items are in the parked file. `docs/tasks-parked.md` line 43 says "P2 above"; that item is finished and sits in `docs/tasks-completed.md` line 15. Moving the text word for word was right. Name the file in each.
3. **Stale lines in the guide**, all older than this commit: "192 tests across 9 test files" (15 and 544; a new repo has 676), a bare `pip install` (304), and "ships with a working README.md and CHANGELOG.md" (704; the block replaces both). Lines 15 and 544 read better with the command than with a new number.

## Not Checked

- macOS and Windows. The BSD `sed` failure is from its documented syntax, not a run.
- The real GitHub URL. Nothing is pushed.
- A live Claude Code edit firing the hook. I ran the hook with a payload.
- The four commands were read, not run in a session.
- Sections 6 to 12 of the guide were read, not followed.
- `/pcc` check 7 printed nothing over the index and unpushed commits before this report was written.
