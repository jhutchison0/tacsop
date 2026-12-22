# Review: ARMORY 1a, the Package Imports as `myproject`

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Refactor review

**Verdict: GO-WITH-FIXES.** The layout change works and meets every line of the 1a Standard. Its tests do not hold it: with the package's internal imports put back to `src.myproject`, the suite still passes 744 tests while an installed `import myproject.decision_science` fails.

Reviewed: `43996b4` on `topic/armory-layout`, parent `eb56848`, against the 1a row, Appendix A1, and the Rollback table of `docs/plans/conop_armory_template_fixes_and_pull_channel.md`. Mutations and experiments ran in scratch clones, each with its own `.venv` (Python 3.12, Linux). Nothing in the worktree changed except this file.

## The 1a Standard

| Standard | Result | Evidence |
|---|---|---|
| The layout test fails first, then passes | Met | The new file on `eb56848`: `3 failed`. On `43996b4`: `3 passed` |
| `git grep -n 'src\.myproject' -- src scripts notebooks .claude` prints nothing | Met | No output, exit 1 |
| Suite green with and without `CI=true` | Met | `suite4.sh`: `TOTAL passed=744 failed=0 skipped=3 errors=0`, both runs |
| A worktree on another checkout's `.venv` tests its own code | Met | Same total. A module broken on purpose in the worktree stops collection; with `pythonpath = ["."]` it still gives `9 passed` |
| The commit message tells other machines to reinstall | Met | Present. See Suggestion 2 for the machine it leaves out |
| The merge with today's `main` (`efbc8a4`) | Green | Merged in a scratch clone, no conflict, `TOTAL passed=744 failed=0 skipped=3 errors=0`, no old-form import |

## Critical

None.

## Warnings

### W1. The suite stays green when code goes back to `src.myproject`

**Where**: `tests/unit/test_package_layout.py`, all three tests.

**Why it matters**: `pythonpath` holds the repo root, and Python treats `src/` there as a namespace package, so `src.myproject` still imports under pytest. The first layout test imports only the top-level `myproject`, whose `__init__.py` is empty. One old-form line, from habit or from an older branch, breaks scripts and installed use, and no test says so. It also loads a second copy of the module, so a patch can land on the copy nobody uses.

| Mutation | Suite | Direct use |
|---|---|---|
| Internal imports of `decision_science/*.py` back to `src.myproject` | `passed=744 failed=0` | `python -c 'import myproject.decision_science'` outside the repo: `No module named 'src'` |
| `scripts/lake_preflight.py` import back | its file: `24 passed` | `python scripts/lake_preflight.py --target dev`: `No module named 'src'` |
| `test_logger.py` patches `src.myproject.utils.logger.ZoneInfo`, and the fallback it guards is broken | `11 passed` (as committed: `1 failed, 10 passed`) | The test checks nothing |
| `src/__init__.py` restored, with or without a reinstall | layout file: `3 passed` | None seen; `test_src_is_not_a_package` does not test what its name says |
| Full reversal: `where = ["."]`, `src/__init__.py`, reinstall | `2 failed, 1 passed` | Caught |

**Fix**: add these two tests to `test_package_layout.py`, with `import re` at the top. They name no package, so they survive a rename. In a clone they pass on `43996b4` (`5 passed`), and one of them fails on each of the first four mutations, and on an old-form import in a notebook.

```python
ROOT = Path(__file__).resolve().parents[2]
NAMES_SRC_ON_PURPOSE = {"test_package_layout.py", "test_shift_left_hook.py"}


def test_nothing_imports_through_src():
    # pytest has the repo root on its path, where `src` still resolves: the suite passes and a script fails.
    old_form = re.compile(r"\b(?:from|import) src(?:\.| import\b)|[\"']src\.\w+\.")
    files = [p for top in ("src", "tests", "scripts", "notebooks") for p in (ROOT / top).rglob("*") if p.suffix in {".py", ".ipynb"}]
    assert [p.name for p in files if p.name not in NAMES_SRC_ON_PURPOSE and old_form.search(p.read_text(encoding="utf-8"))] == []


def test_src_holds_no_init():
    assert not (ROOT / "src" / "__init__.py").exists()
```

### W2. In a worktree on a shared `.venv`, `python -m` and `python -c` now run the other checkout's code

**Where**: a side effect of `where = ["src"]`. It reaches `.claude/commands/session-start.md` Step 1.5 and any hand-run `python -c 'from myproject...'` probe.

**Why it matters**: before this commit, a command run from the worktree's root found `src` in the current directory and used the worktree's code. Now it uses whichever checkout installed the `.venv`, and prints no warning. `machine.py` and `gaps.py` find `config/` and `docs/` from their own path, so they read the other checkout's files too. A reviewer who probes a worktree this way tests the wrong code. pytest and the notebooks are safe; the commit message covers only those two.

```
eb56848, -c from the worktree:   <worktree>/src/myproject/utils/machine.py
43996b4, -c from the worktree:   <other checkout>/src/myproject/utils/machine.py
43996b4, PYTHONPATH=src:         <worktree>/src/myproject/utils/machine.py
```

`python scripts/lake_preflight.py` used the installing checkout's code before this commit as well, so it did not change.

**Fix**: one line in `CLAUDE.md` under Environment Setup: "A worktree needs its own `.venv`. On a shared one, pytest and the notebooks use the worktree's code; for `python -m`, `python -c`, and `scripts/`, set `PYTHONPATH=src`."

### W3. A Level 0 skill now gives a repo on the old layout an import that fails

**Where**: `.claude/skills/lake-conventions/ADOPTION.md` step 4. It copies `scripts/lake_preflight.py` and its test, then says "Fix that import to match the local package name; nothing else is repo-specific."

**Why it matters**: for a repo that imports as `src.<pkg>`, swapping the name was enough until this commit. Now it yields `from <pkg>.utils.machine`, which that repo cannot import. The hub's fleet count of 2026-11-14 found 4 such repos. The failure is loud, but the instruction is wrong. `/session-start` Step 1.5 copied by hand fails the same way.

In a scratch repo on the old layout, package `acme`, following step 4:

| Files copied from | Test | Script |
|---|---|---|
| `eb56848` | `24 passed` | runs |
| `43996b4`, name swapped | `1 error` at collection | `No module named 'acme'` |
| `43996b4`, import written as `src.acme` | passes (`30 passed` with `test_machine.py`) | runs |

`adopt_doctrine.py` itself is safe: run from the old hub and the new one into the same downstream, it wrote identical trees (`diff -r` printed nothing). It copies none of the files this commit changed.

**Fix**: add to step 4: "If your repo imports its package as `src.<pkg>`, write `src.<pkg>.utils.machine`; the hub has imported by the bare name since 2026-12-22." Past doctrine entries that copy hub files at HEAD (2026-08-29, 2026-10-04) stay as written, so the next entry that touches those files should carry the same sentence.

### W4. The commit message is wrong in two places

**Where**: the message of `43996b4`. No remote branch holds the commit, so it can still be amended.

1. **"A repo renamed from the template failed at collection"** is given as the reason for the change, so a reader will take it as fixed. It is not. Renaming by the README's steps still fails, with the same 7 collection errors before and after, because the README leaves `src/` off its list of files to update. Task 1e fixes that. Replacing the name everywhere, as the long guide says, passed on both trees; what 1a fixes there is the import (`No module named 'newname'` before, `import ok` after).
2. **"egg-info and `__pycache__` under src/, which the new install writes there"** is true of egg-info only. After an install and several suite runs, `src/` holds `myproject` and `myproject.egg-info`. A `src/__pycache__` is left over from the old `src/__init__.py`. Ignoring both is still right.

**Fix**: replace the first paragraph's opening with "The package could be imported only as `src.myproject`, while the guide told readers to write `from myproject...`. The README's rename steps still fail at collection until task 1e." Replace the second claim with "egg-info, which the new install writes there, and `__pycache__`, which the old layout left behind".

## Suggestions

### S1. Package detection: filter build leftovers by suffix, not by identifier

**Where**: `scripts/adopt_doctrine.py`, `_detect_package`.

The change is right for every repo on this machine: of 15 with a `src/` directory, 6 went from "multiple" to the one real package, 1 went from `__pycache__` to "none", and 8 did not change. Two layouts that none of them has get a worse answer than before:

| `src/` holds | Before | Now | With the filter below |
|---|---|---|---|
| `my-tool/` | `my-tool` | "no src/<pkg>/ subdirectory found" | `my-tool` |
| `my-tool/`, `assets/` | asks for `--package` | `assets` | asks |
| `pkg/`, `pkg.egg-info/`, `__pycache__/` | asks | `pkg` | `pkg` |

In the second row the installed hook audits `*/src/assets/*.py`, so an edit to `src/my-tool/core.py` logged nothing.

```python
subdirs = [p for p in src.iterdir() if p.is_dir() and not p.name.startswith((".", "__")) and p.suffix not in {".egg-info", ".dist-info"}]
```

### S2. The Rollback row and the reinstall note each miss a case

Reverting 1a needs a reinstall too. After a revert on a machine that had reinstalled, the suite passed (`passed=739`), but `python scripts/lake_preflight.py` failed with `No module named 'src'` until `uv pip install --python .venv -e ".[dev]"` ran again. Add that to the CONOP's Status Log, since its body is append-only.

The commit message says "every other machine". The main checkout on this machine needs the reinstall as well, right after the merge, if its `.venv` predates 1a. Without it, one layout test and Step 1.5 fail.

### S3. The worktree test cannot fail in a checkout with its own `.venv`

Removing `src` from `pythonpath` leaves the layout file at `3 passed` there, as Appendix A1 says. This line catches it in any checkout (`1 failed, 3 passed` with `src` removed, `4 passed` with it):

```python
def test_pytest_puts_src_on_the_path(pytestconfig):
    assert Path(__file__).resolve().parents[2] / "src" in pytestconfig.getini("pythonpath")
```

### S4. Three living texts still describe the old layout

- `tests/unit/test_notebooks.py` line 123: "after the cells insert the repo root". They now insert `ROOT / "src"`.
- `tests/unit/test_shift_left_hook.py`, the comment above the `src.` cases: "a repo laid out like the template import with the src. prefix". Write "laid out like the template before 2026-12-22".
- `.claude/skills/shift-left-testing/ISOLATION.md` lines 36 and 99 show `pythonpath = ["."]`. The plugin needs `.`; add "and `src` in a src layout", which is what the hub now has.

## Checked, No Finding

| Check | Result |
|---|---|
| The four commands the docs give: Step 1.5, `lake_preflight.py`, `adopt_doctrine.py --help`, `propagate_doctrine.py --help` | All run outside pytest. The preflight exits 1 on missing credentials, as documented |
| Both notebooks as plain Python from `notebooks/`, on another checkout's `.venv` and on one from before 1a | Run, and use their own checkout's package |
| Pull without a reinstall | `743 passed, 1 failed`; Step 1.5 and the preflight fail with `No module named 'myproject'`, as the message says |
| Reinstall over an old `.venv` | `744 passed`. A stale `myproject.egg-info` stays in the root, gitignored, with no effect seen |
| Wheel contents | Top level was `src`, now `myproject`. `import myproject.decision_science` works from the installed wheel |
| Coverage on three test files | 20.72% on both trees; `--cov=src` still measures |
| Old-form text in `.claude/`, `docs/design/`, `config/`, and the root docs | None, apart from S4 |

## Not Checked

- Windows, macOS, and Python 3.11.
- The notebooks in a real Jupyter kernel.
- `database.py`, `excel.py`, `slack.py`, and `weights.py`: their optional dependencies are not installed. The diff touches none of them.
- The state of the main checkout's `.venv`, which was out of bounds.
- Real downstream repos beyond the directory names under `src/` that S1 counts.

## Decision

**GO-WITH-FIXES.** Before the merge: W1's two tests, W4's message, and the one-line texts in W2 and W3. S1 to S4 can follow.
