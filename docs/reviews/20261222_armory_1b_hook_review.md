# Review: ARMORY 1b, the audit hook names no package

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Code review (gate surface, CONOP WHETSTONE D4)

**Verdict: GO-WITH-FIXES.** The hook does what task 1b asks: a renamed package keeps its audit, and a checkout under a folder named `src` logs nothing for its `scripts/`. It exited 0 on all 57 hostile and scope cases and printed nothing or one JSON object on each. There are no Critical findings. Six Warnings follow. The first is the same silent failure this task set out to remove: a repo that widens the path filter the way our own doc says now gets no audit and no message.

**Scope**: commits `8885b86` (`[gate]`, the hook) and `d3ed74f` (`[test]`, seven tests and two skill files) on `topic/armory-hook`. Commit `43996b4` (task 1a) has another reviewer.
**Method**: a scratch clone with its own `.venv`. "Old" is the hook at `43996b4`; "new" is the hook at `d3ed74f`. Each probe fed both hooks the same JSON on stdin. bash 5.1.16, jq 1.6, git 2.34.1, Linux.

## Critical

None.

## Warning

### W1. The scope now lives in two filters, and widening the documented one does nothing

**Where**: `.claude/hooks/post-tool-shift-left-audit.sh:48-51` and `:78-81`; `.claude/skills/shift-left-testing/SCRIPTS.md:135`; `ENFORCEMENT.md`, "Propagation".

**What**: `SCRIPTS.md` item 2, reworded in this change, tells a reader to "extend the path filter" to match `scripts/*.py`. `ENFORCEMENT.md` says downstream repos may customize the path patterns. A reader finds the first `case`, adds a pattern, and the second `case` on `$prefix` drops the file. Exit 0, no output, no log line.

**Why it matters**: a consumer with a widened or flat-layout glob that takes this version and re-applies its one-line edit loses the audit without a sign.

**Evidence**: the same one-line edit to each hook, then an edit to a file it should cover.

```
glob */src/*/*.py|*/scripts/*.py, edit scripts/deploy.py    old: MISSING_TEST    new: (nothing)
glob */app/*.py (flat layout),    edit app/core.py          old: MISSING_TEST    new: (nothing)
```

**Fix**: keep the scope in one place. Make the first cut `*.py` and let the path inside the repository decide.

```bash
case "$file_path" in
    *.py) ;;
    *) exit 0 ;;
esac
# ... after prefix is set. This is the one line to edit when a repo's layout differs:
case "$prefix$basename" in
    */src/*/*.py) ;;
    *) exit 0 ;;
esac
```

A repo then adds `/scripts/*.py|` to that one line. I ran this form: it matches the new hook on every scope case, and the one-line widening logs `scripts/d.py`.

### W2. The hook writes its log into repositories that never adopted it

**Where**: `post-tool-shift-left-audit.sh:83-85`.

**What**: the log goes to the root of whatever repository holds the edited file. The old glob limited that to repos with the same package name. The new one matches any `src/<package>/`, so a session here that edits a file in a neighboring repo, or in a submodule with its own `src/`, creates `.claude/audits/` there.

**Why it matters**: that repo has no ignore line for `.claude/audits/`. Its tree goes dirty, and `git add -A` commits a log of absolute home paths. Task 2b ships this hook in a plugin, which widens the exposure.

**Evidence**: `git status --porcelain -uall` in a committed repo with no `.claude/`, after one hook call.

```
old: []
new: [?? .claude/audits/shift-left-violations.log]
```

**Fix**: one line after the scope check. `_repo()` in the tests then needs `(tmp_path / ".claude").mkdir()`.

```bash
[ -d "$project_root/.claude" ] || exit 0    # this repo does not use Claude Code config: leave it alone
```

With this line the neighbor stays clean, and a linked worktree of a repo that tracks `.claude/` is still audited. Both ran. A neighbor that has `.claude/` but no ignore line still gets the file.

### W3. Three layouts lose the audit, and the hook's comment says one of them cannot

**Where**: `post-tool-shift-left-audit.sh:74-76`; the `8885b86` message, "It now matches any src/<package>/ inside the repository".

**What**: `git rev-parse --show-prefix` reports the resolved directory in the innermost repository. So the new hook is silent in three layouts where the old one logged.

| Layout | Old | New |
|---|---|---|
| `src/<package>` is a symlink to another folder in the repo | `MISSING_TEST` | nothing |
| `src/<package>` is a git submodule | `MISSING_TEST`, in the submodule | nothing |
| The repository root is itself named `src` | `MISSING_TEST` | nothing |

**Why it matters**: the comment says a symlink "cannot change it". That holds for a symlink to the checkout and fails for a symlink inside it. The template has none of these layouts, so a new repo is not affected. A consumer with one of them loses the audit in silence.

**Evidence**: probe cases `S_package_symlinked_in_repo`, `package_is_submodule`, `S_root_named_src`.

**Fix**: do not add code. Correct the comment ("a symlink to the checkout cannot change it; a symlinked package folder is judged at its target") and add the three layouts to "Misses" in `ENFORCEMENT.md`.

### W4. Four mutants of the changed lines survive the 27 tests

**Where**: `tests/unit/test_shift_left_hook.py`.

**What**: each of the seven new tests fails when the behavior it names breaks, so none is empty. Four changes to the lines this commit wrote still pass the whole file.

| Mutant | What breaks | Tests |
|---|---|---|
| Prefix computed by cutting `$project_root` off `$file_path`, without asking git | A checkout reached through a symlink under `src/` logs its `scripts/` | 27 passed |
| `*/src/?*` becomes `*/src/*` | `src/solo.py` is audited when the checkout sits under `src/` | 27 passed |
| The out-of-scope branch prints a word before `exit 0` | Stdout is no longer empty or one JSON object | 27 passed |
| The first glob drops `.py` | Markdown and data files under `src/<package>/` log `MISSING_TEST` | 27 passed |

**Why it matters**: the first one is the reason the commit gives for using git's spelling, and no test holds it. The third is the hook's output contract; `_run_hook` checks the exit code and never looks at stdout.

**Fix**: these additions kill all four. They pass on the shipped hook.

```python
def _silent(result):
    return (result.returncode, result.stdout, result.stderr) == (0, "", "")


@pytest.mark.parametrize("name", ["NOTES.md", "__init__.py", "conftest.py", "test_x.py", "x_test.py"])
def test_a_file_the_hook_skips_leaves_no_trace(tmp_path, name):
    repo = _repo(tmp_path)
    (repo / "src" / "myproject" / name).write_text("x = 1\n")
    assert _silent(_run_hook_result(repo / "src" / "myproject" / name))
    assert not (repo / ".claude" / "audits").exists()


def test_out_of_scope_in_a_checkout_under_src_leaves_no_trace(tmp_path):
    (tmp_path / "src").mkdir()
    repo = _repo(tmp_path / "src" / "repo")
    (repo / "scripts").mkdir()
    for edited in (repo / "scripts" / "deploy.py", repo / "src" / "solo.py"):
        edited.write_text("x = 1\n")
        assert _silent(_run_hook_result(edited))
    assert not (repo / ".claude" / "audits").exists()


def test_a_symlink_under_a_folder_named_src_is_not_a_source_tree(tmp_path):
    (tmp_path / "src").mkdir()
    repo = _repo(tmp_path / "real")
    (repo / "scripts").mkdir()
    (repo / "scripts" / "deploy.py").write_text("x = 1\n")
    (tmp_path / "src" / "link").symlink_to(repo, target_is_directory=True)
    assert _run_hook(repo, tmp_path / "src" / "link" / "scripts" / "deploy.py") == ""


def test_a_file_outside_any_repository_leaves_no_trace(tmp_path):
    edited = tmp_path / "src" / "app" / "x.py"
    edited.parent.mkdir(parents=True)
    edited.write_text("x = 1\n")
    assert _silent(_run_hook_result(edited))
```

The symlink test needs the same `OSError` skip as its neighbor for Windows.

### W5. The long guide still says the hook does nothing until you edit it

**Where**: `docs/design/from_template_to_project.md:61`, `:158` (Step 6), `:265-285` (section 4 and its checklist), `:773`.

**What**: the guide marks the substitution CRITICAL and says "If you do not change this, the hook matches nothing and silently logs nothing". The block it tells the reader to find is no longer in the file.

**Why it matters**: a new user hunts for a line that does not exist. ARMORY 1e rewrites Steps 1 to 4 only, so line 61 has an owner and the other three passages have none.

**Evidence**: `grep -c myproject .claude/hooks/post-tool-shift-left-audit.sh` prints `0`. `git diff --stat 43996b4 HEAD -- docs` prints nothing.

**Fix**: correct the passages here, or add Step 6, section 4, and the pitfall to 1e's Standard.

### W6. Commit claims without an `Evidence:` line

**Where**: both commit messages.

`8885b86` carries no `Evidence:` or `UNVERIFIED:` line for four claims: a renamed repo lost the audit; the hook now matches any `src/<package>/`; a checkout under `src` is not read as a source tree; the import scan names a nested module from the same path. `d3ed74f` gives evidence for the suite and none for "three of the seven fail". The table under "Claims re-run" shows all but one hold.

**Fix**: put the evidence in the merge commit message. No history rewrite is needed.

## Suggestion

**S1. The comment puts `tests/`, `docs/`, and `.claude/` out of scope; a `src/<x>/` below them is now audited.** `:43-47`. Editing `tests/fixtures/demo/src/app/core.py`, `docs/src/snippets/ex.py`, or `.claude/skills/k/src/tool/run.py` logs `MISSING_TEST` and tells the agent to write a failing test. The old hook was silent on each. Add one line above the scope pattern: `/tests/*|/docs/*|/.*) exit 0 ;;`. It also covers `.venv/src/`. I ran it, and all of these went silent.

**S2. A nested source tree never finds its own tests.** `:92` and `:109` search only `<root>/tests`. The commit adds nested trees to the scope, and the usual home for their tests is `backend/tests/`. With `backend/tests/test_core.py` present and importing the module, an edit to `backend/src/app/core.py` logs `MISSING_TEST`. A hook with the package name substituted did the same, so this is not a regression. This form logs `OK_TEST_EXISTS`:

```bash
test_dirs=("$project_root/tests")
[ -n "${prefix%%/src/*}" ] && test_dirs+=("$project_root${prefix%%/src/*}/tests")
# then pass "${test_dirs[@]}" to find and to grep
```

**S3. `scripts/adopt_doctrine.py` reports a substitution it no longer makes.** It prints `[copy+sub] ... (myproject → app)`, and `cmp` shows the copy is byte for byte the hub's file. It also refuses a repo with two packages under `src/` until the user passes `--package`, whose only use is that substitution. Its tests pass because they use a made-up hook that still says `myproject`. Drop the substitution and the flag, or open a task.

**S4. Two records are stale.** `CHANGELOG.md` has no entry, though earlier changes to this hook have one. `docs/plans/20261022_hook_channel_and_prompt_audit_entries_draft.md:51` tells a consumer to replace `myproject` in a glob that no longer holds it. That entry is where a consumer should also learn that the scope widened and that `MISSING_TEST` counts will rise.

## What the wider glob reaches

| File edited | Now | Matters to a repo made from this template? |
|---|---|---|
| `src/<renamed>/x.py`, a second package under `src/` | Audited | Yes, and wanted |
| `src/tests/factory.py` | Audited | Little; the template keeps tests outside `src/` |
| `tests/fixtures/**/src/<x>/y.py`, `docs/src/`, `.claude/**/src/` | Audited, wrongly | Some; a false warning per edit (S1) |
| `vendor/lib/src/lib/x.py` | Audited, wrongly | Little; vendored code is seldom edited |
| `backend/src/<x>/y.py` with tests in `backend/tests/` | Audited, always `MISSING_TEST` | When the repo grows a second tree (S2) |
| A file in a neighboring repo | Audited, log written there | Yes, for anyone who works across repos (W2) |
| `src/solo.py`, `app/core.py` with no `src/` | Missed, as before | Little; the template ships `src/<package>/` |
| Symlinked package, package submodule, root named `src` | Missed, was audited | Rare (W3) |
| Changes made through Bash | Missed, as before | Known, an open task in `docs/tasks.md` |

## Hostile input

57 cases, old and new hooks side by side. All exited 0 with empty stdout or one parseable object. The cases: empty and malformed JSON, non-string paths, a missing file, a missing folder, no repository, a bare repository, `.git/` itself, spaces, both quote marks, `$(id)`, newlines in a file, a folder and the root, non-ASCII with and without `LC_ALL=C`, glob and regex characters, names starting with a dash, a submodule, a linked worktree, a worktree under `src/`, five inherited `GIT_*` variables at once, `GIT_TRACE`, an empty prefix, and a read-only root. With git absent from `PATH` the hook also exits 0 and is silent.

Four limits are older than this change and unchanged by it. A NUL in the path or a read-only root puts one line on stderr. A folder whose name ends in a newline is skipped. A relative path with `CDPATH` exported puts the log in a misnamed folder; the harness sends absolute paths.

## Mutation results

29 changed hooks, the old one among them, against 27 tests: 15 killed, 14 survived.

- **Survive and matter, on changed lines**: the four in W4.
- **Survive, rare**: the prefix pattern without its leading slash (`mysrc/` counts as `src/`), and the module name cut at the last `src/` instead of the first.
- **Survive, same behavior**: the first glob loosened to `*/src/*.py` or `*.py`, and the no-repository guard removed. The prefix check covers all three.
- **Survive, older gaps**: `exit 1` when there is no repository; the `__init__.py` and `conftest.py` skip; the `test_*.py` skip; the tool-name filter in both directions. The tests in W4 kill the first three.

## Claims re-run

| Claim | State | Evidence |
|---|---|---|
| The suite: 751 passed, 3 skipped | observed | Four parallel parts in the clone: `TOTAL passed=751 failed=0 skipped=3 errors=0` |
| Three of the seven fail on the old hook, four pass | observed | `3 failed, 24 passed`: the renamed package, the tree below the root, the nested feature-named partner |
| Three tests come from Appendix A2 | observed | The A2 block is in the test file word for word |
| A renamed package lost the audit in silence | observed | Old: exit 0, no output, no log. New: one object, `MISSING_TEST` |
| It matches any `src/<package>/` inside the repository | **refuted** for two layouts | W3: a symlinked package and a package submodule |
| A checkout under `src` is not a source tree | observed | `scripts/d.py` in such a checkout and in such a worktree: no output, no log |
| A nested tree's module is named from the path in the repo | observed | The two mutants that cut elsewhere are killed |
| The gate commit lands alone | observed | `git show 8885b86 --stat`: one file |
| Mode 100755 (1b's Standard) | observed | `git ls-tree HEAD .claude/hooks/`: `100755` |
| A Windows drive letter cannot change the prefix (hook comment) | UNVERIFIABLE here | No Windows machine. The Git Bash run is already queued in `docs/tasks.md` |

## What a consumer gains and loses

The log line format, the JSON object, the log path, and the exit code are unchanged. A consumer that takes this version gets a wider scope and so a higher `MISSING_TEST` count, which feeds the "20 in a month" trigger in `ENFORCEMENT.md`. It loses any filter it had widened (W1) and the three layouts in W3.

## Not checked

- Windows, macOS, and bash 3.2.
- A live Claude Code session. `.claude/settings.json` and the output format did not change.
- Any consumer's copy. The consumer findings come from edits to scratch copies.
- Whether the tests were written before the hook changed. The history shows the hook first, because D4 requires it.

## Verdict

**GO-WITH-FIXES.** Before the merge: W1, W2, and W3's comment in a `[gate]` commit, then W4's tests, with the evidence for W6 in the merge message. W5 may move to task 1e if its Standard names the three passages. The Suggestions can wait.
