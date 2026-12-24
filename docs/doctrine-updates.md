# Doctrine Updates

**Closed 2026-12-24. Do not follow an entry below.** Shared commands, skills, agents and hooks now reach a repo through the `sop` plugin, and 14 of these 20 entries tell a repo to copy or patch a file the plugin ships. What a repo still owes by hand is printed by `scripts/owed.sh`. How doctrine travels now: [propagation-protocol.md](propagation-protocol.md). What became of each entry: [the review of 2026-12-23](reviews/20261223_outgoing_updates_review.md). The entries stay as a record.

---

## 2026-11-16: Notebook Tour Module: a Reader's Value Never Reaches Test Output

The notebook test module leaked the reader's own data into pytest's output when a tour
was committed with an own-data guard switched on, through two channels. That value is a
reader's path or data; in a work repo it can be sensitive, and a CI log keeps it. Both
were found on 2026-11-16 by reviews of first tours in work repos, and the hub fixed both:
copy the module at `cb7617d`, or make the two changes below in your copy. This applies to
every copy taken at `8c3b69a`, `b3890e2`, `97b3c42` or `2ce95e6`.

1. **The guard test** (`4cf6a36`). It failed, as it should, but pytest's assert
   introspection printed the guard's value.
2. **The run test** (`cb7617d`). It executes the own-data cell too, and printed a failing
   cell's error text, and pytest printed the chained exception and frames. An own-data
   cell's error often carries the path: a probe found the value in the output of three of
   four first tours, for shapes such as an unreadable file, an unsearchable directory, an
   over-long name and `~unknownuser`. Now, with any own-data guard set, the run test
   fails with the cell number and error type only.

Audience: every repo that copied `tests/unit/test_notebooks.py` from the hub.

### Detect

```bash
# Each prints a line if your copy lacks that fix:
grep -n 'assert isinstance(value, ast.Constant) and value.value is None' tests/unit/test_notebooks.py
grep -c 'withheld' tests/unit/test_notebooks.py | grep -x 0
```

### The changes

In `test_the_own_data_cell_is_committed_switched_off`, replace

```python
            assert isinstance(value, ast.Constant) and value.value is None, f"{path.name} commits {name} switched on"
```

with

```python
            switched_off = isinstance(value, ast.Constant) and value.value is None  # outside the assert: a failure must not print the value
            assert switched_off, f"{path.name} commits {name} switched on"
```

In `test_every_code_cell_runs_in_order_over_the_committed_fixtures`, replace the cell loop

```python
        for number, cell in enumerate(cells(path, "code")):
            try:
                exec(compile(source(cell), f"{path.name}[cell {number}]", "exec"), namespace)
            except (Exception, pytest.skip.Exception, pytest.xfail.Exception) as error:  # a cell may not skip itself
                pytest.fail(f"{path.name} code cell {number} raised {type(error).__name__}: {error}")
```

with

```python
        for number, cell in enumerate(cells(path, "code")):
            withheld = None
            try:
                exec(compile(source(cell), f"{path.name}[cell {number}]", "exec"), namespace)
            except (Exception, pytest.skip.Exception, pytest.xfail.Exception) as error:  # a cell may not skip itself
                if not any(namespace.get(guard) is not None for guard in OWN_DATA_GUARDS):
                    pytest.fail(f"{path.name} code cell {number} raised {type(error).__name__}: {error}")
                withheld = type(error).__name__  # with a guard set, the error may carry the reader's value
            if withheld:  # raised outside the except block, so no chained error is printed
                pytest.fail(f"{path.name} code cell {number} raised {withheld} with an own-data guard set; message withheld", pytrace=False)
```

The second `pytest.fail` must stay outside the `except` block: inside it, pytest prints
the chained error even with `pytrace=False`. Where your formatter wraps lines, put the
comments on their own lines. Change nothing else. With every guard `None`, failures print
in full, as before. The hub drove each change with a test that commits a marker value and
fails while the marker reaches pytest's output.

### A rule for the own-data cell (rule 5)

The module now withholds a failing cell's error while a guard is set, and the cell still
never puts the reader's value in an error message or a printed line: say which guard is
wrong, not what it holds, and raise `from None`. `--showlocals` (`-l`) prints every
local, guard values included; it is pytest's opt-in, and no CI line should use it.

### Action required

1. Run Detect. Make each change it calls for.
2. Check with a marker string, not only a bare one: set each own-data guard, alone and
   all together, to a value carrying a marker in each of these shapes (a bare string, a
   missing file, a directory, an unreadable file, a file in an unsearchable directory, a
   name too long for the file system, `~unknownuser/...`, a non-UTF-8 file, a URL). Run
   the **whole** module under `--tb=auto` and `--tb=long`, confirm the marker never
   appears, and `git restore` the notebook after each.
3. Read the own-data cell's `raise` and `print` lines for any that carry the reader's
   value.

### Rollback

Restore the single `assert` line and the five-line loop. Nothing else depends on them.

---

## 2026-11-16: Notebook Tour Correction: the Module to Copy, and Rules From Thirteen Reviews

This corrects the entry "2026-11-14: A Notebook Tour, Held by the Suite". That entry told
you to copy the test module at `8c3b69a`; copy it at `2ce95e6` instead. The newer
module refuses a tour committed with its own-data guard switched on, which `8c3b69a`
passed, and a repo whose tour draws nothing sets three constants and deletes nothing.
The rules added below come from thirteen first tours built on 2026-11-14 and 2026-11-15,
each reviewed by `code-reviewer`. Every review found a fault the 2026-11-14 rules did not
name, and the same faults recurred across repos.

Nothing breaks in a repo that already adopted the 2026-11-14 entry: your copy of the module
stands alone and keeps working. Re-copy it to gain the guard test ("If you already adopted
it", below).

Audience: as the 2026-11-14 entry, every Python repo a newcomer would have to be shown.
Read that entry first; this one changes its row 1 and its step counts and adds rules.

### What changed in the module

| Hub commit | Change |
|---|---|
| `b3890e2` | A new test: each own-data guard is committed as `None`. A tour committed with its guard on passed `8c3b69a`, so the suite would read the reader's data on every run. |
| `97b3c42` | The guard test reads annotated, walrus, augmented and tuple assignments. A later review evaded the plain-assignment check with each. |
| `2ce95e6` | `DISPLAY_HOME` is renamed `PACKAGE`: twelve of thirteen tours draw nothing, and the old name described a figure source they do not have. `DISPLAY_NEEDS = None` means the tour draws nothing, and the run test then never skips. The import test is split into `test_it_imports_the_package` and `test_it_imports_no_charting_library`, so each fails for one reason. A cell that calls `pytest.skip()` or `pytest.xfail()` now fails the run test; before, the run ended as skipped and pytest exited 0. |

Two forms still evade the guard test and are left to review: `globals()["MY_X"] = path`
and a `for` target. Three module changes the reviews proposed are not in this commit:
formatting at 88 columns, failing a tour that leaves `os.environ` changed, and an
override for `NOTEBOOK_DIR`. The module's lines run past 100 columns; if your CI formats
`tests/`, let it reformat your copy.

### If you have not adopted the 2026-11-14 entry yet

Follow its steps, with these replacements.

- **Row 1**: `git -C <hub checkout> show 2ce95e6:tests/unit/test_notebooks.py > tests/unit/test_notebooks.py`,
  or the same path at that commit from the hub's remote. Set three constants and delete
  nothing:
  - `PACKAGE`: the dotted name as the notebook imports it. `pkg` or `pkg.report` in a src
    layout; `src.pkg` only where the import really is `src.pkg`.
  - `DISPLAY_NEEDS`: the optional dependency the package draws with, or `None` if the tour
    draws nothing.
  - `OWN_DATA_GUARDS`: the names the own-data cell sets, each committed as `None`.

  If your tests live elsewhere, fix `NOTEBOOK_DIR`'s count of `.parent`.
- **Step 1**: with no notebook yet, expect `1 failed, 5 skipped`.
- **Step 3**: write the tour until the module reports `6 passed` and no `skipped`.
- **Step 4**: run each mutant without `-x` and compare its count with the table, then
  negate each assert in turn and report any survivor (rule 4 below).

| Mutant (one at a time, restored after) | Expect | The test that fails |
|---|---|---|
| A saved output in a code cell | 1 failed | `test_it_is_committed_without_outputs` |
| One assert negated | 1 failed | the run test |
| A cell that raises | 1 failed | the run test |
| A cell that calls `pytest.skip()` | 1 failed | the run test |
| `import matplotlib` in a cell | 2 failed | `test_it_imports_no_charting_library` and the run test |
| An own-data guard switched on | 1 failed, or 2 where the own-data cell then reads a file that is not there | `test_the_own_data_cell_is_committed_switched_off`, and then the run test |

The run test is `test_every_code_cell_runs_in_order_over_the_committed_fixtures`. Counts
measured on the hub's tour at `2ce95e6`.

### If you already adopted it

Your copy keeps working. To take the new module, copy it at `2ce95e6` and set the
three constants: `PACKAGE` takes your `DISPLAY_HOME` value; `DISPLAY_NEEDS` takes your
value, or `None` if you deleted it; `OWN_DATA_GUARDS` names your guards. Carry over any
local edit you made and say upstream why you made it. The module should report `6 passed`.
If you keep your copy instead, check that it has
`test_the_own_data_cell_is_committed_switched_off`: without it, nothing stops a tour
committed with its guard on.

### Rules added

Each line is a fault at least one review found in a built tour.

**Rule 1a: hermetic, not only offline.**

- A cell that runs `git` or another program drops inherited `GIT_*` variables and closes
  global and system config. One tour committed into an outer repository through an
  inherited `GIT_DIR`.
- Point per-user caches, config files and installed-package metadata at an empty temporary
  location. One tour's results differed by machine while making no network call.
- Blocking `socket.connect` does not block a name lookup or a lazy first-use download.
  Block `socket.getaddrinfo` and stub the loader.
- A committed config file the package hardcodes may be read once a reviewer has screened
  it. `os.chdir` in `try/finally` inside one cell is the accepted workaround.
- In a repo whose suite makes live requests or runs device tests, run named test paths,
  never the whole suite.

**Rule 4: asserts.**

- Negate every assert, one at a time, and report survivors. This is the only mechanical
  check that reaches rule 4.
- Negation cannot see a true assert under a false sentence. For each section, ask: would
  this assert fail if the sentence above it were false? Check that the product calls each
  method a section rests on; three tours were built on a function nothing calls.
- Check an assert on a reduced value (a time of day, a rounded number, a prefix, a subset)
  against what the reduction drops. One such assert hid a wrong date.
- Where the package turns an exception into a warning, assert the warnings are clean.
- Assert a claim that something does not exist yet (`find_spec(...) is None`), so the tour
  fails when that changes.

**Rule 5: hands-on.**

- The change-it cell's asserts hold for every value its text suggests. Four tours failed
  on their own suggested values.
- The own-data cell reads data and never executes a string the reader supplies.
- Where a result depends on a reference fitted from the fixtures (a baseline, a
  calibration), the reader's data scored against it is wrong in a known direction. The
  cell takes the reader's own reference or stops before the score.
- The own-data cell takes its dates and clock from the reader's data, refuses a URL, and
  suggests no file name inside the repo unless an ignore line covers it.
- A safeguard on the main path (a machine gate, an arming flag) may be stood in for over
  invented fixtures, inside one cell, and never in the own-data cell. The tour states each
  such flag's default and tells the reader not to change it.

**Rule 6: fixtures and output.**

- Where a file mixes public and invented data, label each table. Where the format has no
  comment syntax, label it in the opening cell and in the test docstring.
- A generated fixture ships its generator.
- No printed line carries an absolute path. Where results would be sensitive, the printed
  output says "invented", not only the fixture.

**New rules.**

- Every cell is safe to run twice, and a patch starts and stops inside one cell. A patch
  closed in a later cell leaked into the rest of the suite when a cell between them failed.
- A defect the tour finds is stated in its cell, pinned by an assert marked as a known
  defect, and filed as a task. Fixing the defect then fails the tour until its text is
  updated.
- The opening cell says what the tour does not show. Where the repo is mid-build, it names
  the full path and the part that runs today.

### Steps added

- **Detect**: look for anything that enumerates top-level tracked paths. One repo copies
  its tree into agent worktrees, and a new `notebooks/` folder carried a task's answer
  there until its tripwire test failed. In such a repo the 2026-11-14 Rollback's "nothing
  else depends on these files" is false.
- **Row 2**: split the model's first cell in two, path setup then imports, so ruff's
  per-cell E402 needs no suppression. Put a working-directory assert, with a message,
  above the first fixture read.
- **Row 4**: a repo with no `pyproject.toml` puts `ipykernel>=6.0` in
  `requirements-notebook.txt`.
- **Row 5**: run the README's install line in a venv built from nothing. A hand-patched
  build venv hid a broken dependency spec from every test. Name the front end (below).
- **Row 6**: where a repo already has teaching notebooks, ask whether the tour gives away
  what they ask the learner to predict.
- **New row**: a repo that ignores `*.ipynb` adds `!notebooks/tour_*.ipynb`.
- **New row**: where ruff lints notebooks, run `ruff check .`. If an ignore is needed, it
  is E402 only, for `notebooks/**/*.ipynb`.
- **Subject-matter repos**: a tour that explains a method (game theory, stylometry, a
  scoring model) needs a reader who knows the subject, or the repo's oracle tests as the
  reference. An assert can be true and match its sentence while the sentence teaches the
  wrong concept.

### Front ends

The hub's tour ran top to bottom in VS Code on 2026-11-16, with the Jupyter extension and
the kernel set to the repo's `.venv`, holding the `notebook` extra and no notebook server.
Closing without saving left the file unchanged. Saving after a run writes the outputs into
the file, and rule 2 then fails the suite: clear all outputs before saving, or
`git restore` the notebook. A browser front end needs `jupyterlab` or `notebook`, which
the extra does not hold. The README says which front end the tour expects and that a run
is closed without saving.

### For whoever briefs agents to build a tour

- Pass `--python` an absolute path or one starting with `./`. uv reads a bare name as a
  version request; one reviewer's install landed in the hub's own venv that way.
- Build in a worktree outside the tree that propagation discovery scans, on a topic
  branch, unpushed.
- Forbid outside lookups. Where the repo has device or network tests, name the tests a
  reviewer may run. Require every probe and scratch directory to be removed.
- The reviewer re-runs the builder's "whole suite passed" after the last commit. One was
  wrong: the builder ran the suite before staging, so a test that reads tracked files
  never saw the new folder.

### Rollback

Copy back the module you had and reset its constants. The rules and steps added here are
review guidance; nothing depends on them.

---

## 2026-11-14: A Notebook Tour, Held by the Suite

A working repo should carry one notebook that walks its main path, from a raw input to a
result a person can see, over small committed fixtures. The test suite runs every cell of
that notebook wherever its dependencies are installed, so a broken cell fails the suite,
and refuses a notebook committed with outputs, so a reader's own data is not published
by accident.

The practice came from `assay` on 2026-11-14 and was repeated at the hub the same day
(`a7ab4ca`, test module hardened in `8c3b69a`): `notebooks/tour_from_a_model_to_a_ranking.ipynb` walks the decision science
package from a YAML model to a ranking and three figures. Building it found a crash and a
silent wrong answer in `exponential()` and a figure whose description was wrong. Four
mutants of the notebook (a saved output, a false assertion, a `matplotlib` import, a cell
that raises) each failed the module; a review then found eleven cheaper evasions, which
the module at `8c3b69a` also refuses. The full case, with suggestions by repo shape,
is `docs/plans/20261114_notebook_tour_proposal.md` in the hub.

This entry is additive and optional. The evidence is two repos and one author.

Audience: every Python repo a newcomer would have to be shown. A repo with no importable
Python package (documents, CAD, another language) has nothing to tour by this entry.

The hub's lead may build a first tour in your repo on a branch named
`topic/notebook-tour`, unpushed and unmerged. If that branch exists, review it before
doing the steps below by hand; merge it, change it, or delete it.

### The rules

| # | Rule | Held by |
|---|---|---|
| 1 | The suite runs every code cell, in order, in one namespace, with the working directory at `notebooks/`. No kernel. | the test module |
| 1a | The cells read only committed fixtures. No network, no secrets. | review (and the isolation tripwire, in a repo that has `tests/isolation.py`) |
| 2 | The notebook is committed with no outputs, no attachments, and no widget state. | the test module |
| 3 | The notebook imports the repo's package and imports no charting library. A figure comes from a function in the package; a table or a printed line is also a result. | the test module for imports; review for a cell that draws on a figure the package returned |
| 4 | Each code cell asserts what the text above it claims. | review |
| 5 | The tour ends hands-on: a cell to change, a cell that fails on purpose and prints the real error, and a cell for the reader's own data behind a guard that is off by default. | review |
| 6 | Fixtures are invented or public, small, committed, and say which in a comment. | review |
| 7 | The kernel is its own extra, `notebook`, holding `ipykernel` alone, and is left out of `all`. | review |

### Detect

```bash
# Every tracked notebook, then the test module that holds notebooks/ (no second line: nothing holds them):
git ls-files '*.ipynb'; git ls-files '*test_notebooks.py'
# Tracked notebooks with saved outputs or execution counts (prints each):
git ls-files -z '*.ipynb' | python3 -c "
import json, sys
for f in filter(None, sys.stdin.read().split('\0')):
    nb = json.load(open(f, encoding='utf-8'))
    if any(c.get('outputs') or c.get('execution_count') for c in nb.get('cells', []) if c['cell_type'] == 'code'): print(f)"
# A first tour already built for you (prints the branch if it exists):
git branch --list topic/notebook-tour
```

A repo with no notebook has nothing to fix; it has a tour to gain.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `tests/unit/test_notebooks.py` | **CUSTOMIZE** | Copy it from the hub at `8c3b69a`: `git -C <hub checkout> show 8c3b69a:tests/unit/test_notebooks.py > tests/unit/test_notebooks.py` (on a machine with no hub checkout, fetch the same path at that commit from the hub's remote once the commit is pushed). Set `DISPLAY_HOME` to the dotted name as the notebook imports it: `pkg` or `pkg.report` in a src layout, `src.pkg` only where the import really is `src.pkg`. Set `DISPLAY_NEEDS` to the optional dependency its figures need. Most repos draw nothing: then delete the `pytest.importorskip(DISPLAY_NEEDS)` line, the `MPLBACKEND` line, and the constant, and the run test can never skip. If your tests live elsewhere, fix `NOTEBOOK_DIR`'s count of `.parent`. |
| 2 | `notebooks/tour_from_<input>_to_<result>.ipynb` | **WRITE** | Your own. The hub's notebook is a model of the shape, not content to copy: an opening cell that names the fixtures and puts the package's parent directory on `sys.path` (the repo root at the hub, where the import is `src.myproject`; `ROOT / "src"` in a src layout), numbered sections that each end in asserts, the hands-on sections, and a "Where next" list. Cells must be plain Python: no `%` magics, no `!` commands, no top-level `await`, no `display()`; use `print`. A function that returns a figure never calls `show()`. |
| 3 | Fixtures under your tests' fixture directory | **WRITE** | Invented or public, small, with a comment saying which. |
| 4 | `pyproject.toml` | **PATCH** | Add `notebook = ["ipykernel>=6.0"]` under `[project.optional-dependencies]`. Do not add it to `all`, if you have one. |
| 5 | `README.md` | **PATCH** | One short section: what the tour shows, the install line (`uv pip install --python .venv -e ".[notebook]"` plus any extra the figures need), and that the suite runs it. |
| 6 | Existing notebooks | **CUSTOMIZE** | Coupled to row 1: the test module holds every `.ipynb` under `notebooks/`, subfolders included. Clear their outputs and make them run over fixtures as plain Python, or move the ones that cannot (exploration, one-off analysis) out of `notebooks/` and say where they went. A notebook moved out keeps its outputs in git: clear them, or keep the file untracked. Commit row 6 on its own, so it can be reverted alone. Do not clear the outputs of a notebook that git does not track until you have a copy; the outputs may be the only record of the run. To clear: `python3 -c "import json,sys; f=sys.argv[1]; nb=json.load(open(f,encoding='utf-8')); [c.update(outputs=[],execution_count=None) for c in nb['cells'] if c['cell_type']=='code']; json.dump(nb,open(f,'w',encoding='utf-8'),indent=1)" notebooks/<name>.ipynb` |

### Action required

1. Write the test first: copy the test module (row 1), set its constants, and run it. With no notebook yet, see `test_there_is_a_notebook_to_hold` fail and three tests skip. With existing notebooks, see them fail and do row 6 first.
2. Build the fixture for your repo's main path under your tests' fixture directory (row 3).
3. Write `notebooks/tour_from_<input>_to_<result>.ipynb` until the module reports `4 passed` and no `skipped`. A skip means no cell ran: install the `DISPLAY_NEEDS` dependency in the environment the suite runs in (your `dev` extra or your CI install line). Clear all outputs.
4. Stage the notebook (`git add notebooks/<tour>.ipynb`). Break the working copy three times, one at a time: save an output, falsify one assert, add `import matplotlib`. Confirm each fails, and run `git restore notebooks/<tour>.ipynb` after each. Finish with `git diff --quiet notebooks/` and a passing run.
5. Add the `notebook` extra and the README section.

### Rollback

Delete the tour notebook (`notebooks/tour_*.ipynb`), the test module you copied, and the
tour's fixtures; remove the `notebook` extra and the README section. Delete `notebooks/`
only if the tour created it. If you did row 6, revert that commit (`git revert <commit>`)
to bring back the outputs and the old paths. Nothing else depends on these files.

---

## 2026-10-04: The State Block Leaves the Config (picture slice 2; `maintaining-project-context` 1.1.0)

The second slice of the common operating picture, after the gap register in the 2026-10-04
entry "The Common Operating Picture" (the skill's entry; a notification lists it first). A sentence of state kept in a maintained file reads as current after it stops
being true. At the hub on 2026-10-04, three did: `README.md` said 189 tests while the
suite ran 491, and `CONTEXT.md` and `LANGUAGE.md` named the 2026-04-21 propagation as
the latest after three later cycles. Slice 2 removes the places such sentences lived and
pins their absence with a test.

`config/project.yaml` holds identity only. The campaign focus moves to a `## Focus`
section at the head of `docs/tasks.md`, written as intent with absolute dates; the last
session is the newest file in `docs/sessions/`; known unknowns are already in the gap
register. `/session-start` tags every summary line with where it came from (`measured`,
`identity`, `record`, `intent`, or `register`), so the first thing an agent reads in a
session separates what was measured that turn from what a document held when it was
written. `CONTEXT.md` Current State names where each part of the state lives and holds
no snapshot.

This takes the parts of `/session-start`, `/session-end` and `/sitrep` named in rows 2 to 4
out of the skill entry's row 6 (DEFER). Rendering a picture at `/session-start` is slice 3
and stays deferred, as does `/task brief`.

Audience: every repo with a `state:` block in its config or a Current State snapshot in
its `CONTEXT.md`.

Reversible: restore the block and the command text from git, and delete
`tests/unit/test_state_block.py`.

### Detect

```bash
# A state block, or a command that writes or reads one:
grep -n -E '^state:|active_work|last_session' config/project.yaml .claude/commands/*.md CONTEXT.md .claude/README.md
# A count or a percentage that drifts, kept in an orientation file:
grep -n -E '\b[0-9][0-9,]*(\.[0-9]+)?(%| ([a-z]+ )?(tests?|repos?|repositories|consumers?|agents?|passed|passing)\b)' README.md CONTEXT.md LANGUAGE.md CLAUDE.md .claude/README.md | grep -v -i -E 'level[ -][0-9]+ agent'
# A "latest" pinned to a date:
grep -n -i -E '(most recent|latest)[^.]*20[0-9]{2}-[0-9]{2}-[0-9]{2}' README.md CONTEXT.md LANGUAGE.md CLAUDE.md .claude/README.md
```

Any hit is a line this slice moves.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `config/project.yaml` `state:` block | **CUSTOMIZE** | Write `active_work`'s content into a `## Focus` section at the head of `docs/tasks.md` as intent: the order of the next steps, absolute dates, no counts. Then delete the block and add the hub's comment. `last_session` needs no new home. Anything else in the block goes to its one home: identity stays in the config, a gap goes to the register, a measurement becomes the command that takes it. |
| 2 | `/session-end` Step 4.5 | **PATCH** | Replace it with the hub's "Update Focus and Gaps". `adopt_doctrine.py` skips an existing `session-end.md`, so patch by hand. |
| 3 | `/session-start` Steps 3, 3.5, 3.7 and 5 | **PATCH** | Copy Step 3 (the newest session doc by name, not by modification time, which a fresh clone makes equal), the Focus bullet, Step 3.7 (read the gap register; it needs slice 1's register), and Step 5's tags and rule. Keep your own summary items and give each a tag. |
| 4 | `/sitrep` sources 1 and 2, `.claude/README.md` Work Organization | **PATCH** | Both read the Focus section instead of `state.active_work`. |
| 5 | `CONTEXT.md` Current State, Reading Order, and the artifact table | **CUSTOMIZE** | Replace the snapshot with where each part of the state lives; the hub's list is the model. |
| 6 | `.claude/skills/maintaining-project-context/` 1.1.0 | **TEMPLATE-COPY** | `adopt_doctrine.py` copies it only where the directory is absent; diff an existing copy and patch it. |
| 7 | Counts in `README.md`, `LANGUAGE.md`, `CLAUDE.md`, `.claude/README.md` | **CUSTOMIZE** | Replace each count of tests, repos, consumers, or agents with the command that measures it, not with today's number. |
| 8 | `tests/unit/test_state_block.py` | **CUSTOMIZE** | Copy it and cut `SURFACES` and `ORIENTATION` to the files your repo has. |
| 9 | `/pcc` check 5's task-list range | **PATCH** | Change `sed -n '/^## Active/,/^## Completed/p' docs/tasks.md` to `sed -n '1,/^## Completed/p' docs/tasks.md`, so the Focus section's paths are checked. Commit it alone, per check 6. |

### Action required

1. Move `active_work` into `## Focus`, delete the `state:` block, and add the comment (row 1).
2. Patch `/session-end`, `/session-start`, `/sitrep` and `.claude/README.md` (rows 2 to 4).
3. Rewrite `CONTEXT.md` Current State and update `maintaining-project-context` (rows 5 and 6).
4. Replace drifting counts with commands (row 7), copy the test (row 8), and run it.
5. Widen check 5's task-list range (row 9) in its own commit.

### Rollback

Move the Focus section's steps back into `active_work` and restore the `state:` block, the
four commands, `CONTEXT.md`, and check 5's range from git; return
`maintaining-project-context` to 1.0.0; delete `tests/unit/test_state_block.py`.

---

## 2026-10-04: The Common Operating Picture (`maintaining-the-common-operating-picture` 0.1.2)

A new Level 0 skill for how a repo knows its own state. A statement about a host, a
count, a schedule or a coverage figure goes stale the moment it is written, and a stale
sentence reads exactly like a fresh one. Two sessions in `assay` lost a day each to that:
one argued a wave gate already satisfied, off a plan line that stated a measurement; one
built on a config sentence about which checkout a timer ran, which was false on the box
it was read on. The repo's sole-source-of-truth config had grown to 61.5 KB, 57 KB of it
hand-written state.

The skill is two ideas and eight rules. Mark every line as a measurement (value, time,
collector, subject, universe, shape) or an estimate (a range, a basis, the observation
that would prove it wrong). Place every line by how it moves: measurements in a generated
report outside every checkout, estimates and gaps in a tracked register pinned by tests,
intent in plans, history in records. The vocabulary is defined once with its ADP 5-0 and
ADP 6-0 sources, so `assessment` is the process and never a line, and a periodic report
is a measurement at its stamp and an estimate thereafter.

It was drafted after a three-agent pre-draft review (proposer, code-reviewer,
decision-scientist) of an earlier eight-rule draft; the review's findings are in the
skill's `EXAMPLES.md` and in the `assay` session record of 2026-10-04. The success
criterion is open and takes the five-session shape when the first repo renders a picture.

Audience: every repo. A repo with one box and no shared store adopts the same skill; the
degenerate cases are stated in `ADOPTION.md`.

Reversible: delete the directory and the CLAUDE.md section. If you adopted rows 4 and 5,
also restore `known_issues`, revert row 5's two edits, and delete
`test_known_unknowns_live_only_in_the_register`, which fails once the key returns.

### Detect

```bash
# A config file carrying state prose, the rule 1 smell:
grep -c -E '^\s+(active_work|known_issues|last_session):' config/project.yaml
# A plan gate that states a measurement instead of naming a command, the rule 7 smell:
grep -n -i -E 'still (unswept|pending|open)|suite green at [0-9]+' docs/plans/*.md
```

Any hit is a line the skill moves.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/maintaining-the-common-operating-picture/` | **TEMPLATE-COPY** | Level 0: `adopt_doctrine.py` copies it. Four files. |
| 2 | `CLAUDE.md` Picture Style section | **PATCH** | The ambient kernel, beside Prose, Figure and Claim Style. Copy the section verbatim. |
| 3 | A gap register under `docs/` plus its test | **CUSTOMIZE** | The first slice (`ADOPTION.md`). The rows are yours; keep the header. The hub's register is `docs/gaps.md`, checked by `problems(text)` in `src/myproject/utils/gaps.py` and pinned by `tests/unit/test_gaps.py`. In a repo laid out like the template (`src/<pkg>/utils/`, tests importing `src.<pkg>`), both copy with the package name in the test's import changed and the parameters of `test_known_unknowns_live_only_in_the_register` cut to the commands your repo has. Another layout changes `parents[3]` in `gaps.py`: set the index so `REGISTER` resolves under your repo root and check it, `.venv/bin/python -c 'from src.<pkg>.utils import gaps; print(gaps.REGISTER.exists())'` must print `True`. A delivery note to `assay` prescribed `parents[2]` for a package that was not flat; the checker would have read a register above the repo root and found nothing (its review, 2026-10-05). |
| 4 | `config/project.yaml` `state:` block | **CONDITIONAL** | Where the config carries `known_issues`: the list moves with the first slice, each entry to its one home (a known unknown to a gap row, a defect to the task list, a decision to its record, an operating note to the command it governs), and the key is deleted. The rest of the block waits for the second slice (`ADOPTION.md`). A repo whose house rules protect a known-issues entry as a record may instead keep the key archive-only, pinned by a test that no open item sits under it (`assay`, 2026-10-05); the hub deleted the key. |
| 5 | `/session-end` Step 4.5, `/sitrep` sources and output | **PATCH** | Both write and read the gap register instead of `known_issues`. Patch both by hand: `adopt_doctrine.py` never overwrites, so it skips `session-end.md` in any repo that has one. Copy the hub's Step 4.5 `docs/gaps.md` bullet, and `/sitrep`'s third source and GAPS block. |
| 6 | `/session-start`, `/task brief`, and the rest of `/session-end` and `/sitrep` | **DEFER** | Rewrites land in the hub once the first repo has rendered a picture; until then the kernel governs what they may say. |

### Action required

1. Re-run `scripts/adopt_doctrine.py` from your repo root, or copy the directory:

```bash
cp -r ~/projects/github/tacsop/.claude/skills/maintaining-the-common-operating-picture .claude/skills/
diff -r ~/projects/github/tacsop/.claude/skills/maintaining-the-common-operating-picture .claude/skills/maintaining-the-common-operating-picture && echo identical
```

2. Add the Picture Style section to `CLAUDE.md` after Claim Style.
3. Write the first slice: one gap, two fields, one test. Move `known_issues` into it in
   the same commit (row 4) and patch `/session-end` Step 4.5 and `/sitrep` (row 5).
   Record a `COP:` line in the session doc when the picture is first rendered, which
   opens the success window.

### Rollback

Delete the directory, remove the CLAUDE.md section and the `adopt_doctrine.py` line. If
you adopted rows 4 and 5, restore `known_issues` from the register's open rows, revert
the Step 4.5 and `/sitrep` edits, and delete `test_known_unknowns_live_only_in_the_register`,
which fails once the key returns.

---

## 2026-09-18: CI Fix: `uv venv --clear` After `setup-uv` (`shift-left-testing` 2.1.1)

The workflow example in `shift-left-testing/CI.md` fails on current uv, and every
repo that copied it fails with it. The job dies in "Install dependencies" with
exit 2, a few milliseconds in, before any test runs.

The cause: `setup-uv@v5`, given a `python-version`, runs `uv venv` itself. The
example then ran a bare `uv venv`, and current uv refuses to overwrite an existing
environment ("A virtual environment already exists at: .venv"). Found 2026-09-18
in `fist` on its first self-hosted run (uv 0.12.16); reproduced in the runner's
workspace with the runner's own uv; the `.venv` was born inside the `setup-uv`
step. It is not specific to a self-hosted runner: a hosted runner installs the
same uv.

Audience: every repo whose workflow uses `astral-sh/setup-uv` with a
`python-version` input followed by a bare `uv venv`. A repo that installs Python
another way (`actions/setup-python`, a container) is not affected.

Reversible: a one-flag change. Rollback below.

### Detect

```bash
grep -nE '^\s*uv venv\s*$' .github/workflows/*.y*ml
```

Any hit in a workflow that also uses `setup-uv` with `python-version` is the
defect. On 2026-09-18 the hub's clones showed it in `stx-server` (`tests.yml`) and
`veil-engine` (`ci.yml`); `fist` was fixed the same day.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.github/workflows/*.yml` install step | **PATCH** | `uv venv` becomes `uv venv --clear`. One flag; nothing else in the step changes. |
| 2 | `.claude/skills/shift-left-testing/` | **TEMPLATE-COPY** | Level 0: re-copy from the hub. 2.1.1 changes `CI.md` and the version lines of `SKILL.md` only. |
| 3 | `setup-uv` cache inputs | **CONDITIONAL** | Only for a repo that runs on a self-hosted runner: `enable-cache: auto` and `cache-local-path: ~/.cache/uv`. The default cache sits under `RUNNER_TEMP`, which a self-hosted runner wipes after every job. |

### Action required

1. Patch the workflow:

```yaml
      - name: Install dependencies
        # --clear: setup-uv@v5 has already run `uv venv` for python-version, and
        # uv refuses to overwrite an existing .venv without it (exit 2).
        run: |
          uv venv --clear
          uv pip install -e ".[dev]"
```

`--clear` holds whether or not the action created the environment first
(`setup-uv` v6 makes that opt-in), so it is safe to apply without checking which
version of the action a repo pins.

2. Re-copy the skill from the hub and verify:

```bash
cp -r ~/projects/github/tacsop/.claude/skills/shift-left-testing .claude/skills/
diff -r ~/projects/github/tacsop/.claude/skills/shift-left-testing .claude/skills/shift-left-testing && echo identical
```

3. Push, and read the run. The install step now passes; a failure after it is a
   different defect.

### One lesson that travels

A dry run of a workflow's `run:` lines on your own box is not a dry run of the
workflow. `fist`'s shell steps passed for both interpreters and the job still
failed, because the action in front of them had already changed the workspace.
Read what each `uses:` step does, or say the dry run covers the shell lines only.

### Rollback

Remove the flag. The job returns to failing on current uv, so there is no reason
to, short of pinning uv below the release that added the refusal.

---

## 2026-08-30: Home Storage for Personal Repos (`lake-conventions` 1.1.0)

The 2026-08-29 entry scoped `lake-conventions` to work repos and said personal
repos should "skip Part 2 entirely." This entry retires that skip. The skill now
covers both storage systems the fleet writes to, and the new sidecar,
`HOME-STORAGE.md`, is for the personal side: writing bulk data to home network
storage with **no address in git**.

Audience: personal repos (git remote on a public host such as `github.com`)
that write bulk data. Work repos: no action; refresh your Level 0 copy of the
skill whenever convenient and nothing in your behavior changes, because the
routing gate below stays closed for you. Fully additive; rollback below.

### The governing rule

A personal project gets access to home storage. None of the actual addresses
go into git. The committed skill advises agents where to look; each machine's
environment and local configuration carry the real paths.

Two supporting lines, both falsifiable:

- **Routing**: the project's scope selects the storage system. Work-scoped
  data goes to the lake, personal-scoped data goes to home storage, and
  crossing that line is a human decision made explicitly, never a fallback or
  a convenience.
- **Boundary**: committed config may point at code and docs (tilde-relative,
  no usernames). Only the environment points at data. Anything that resolves
  over a network (a UNC path, a hostname, an IP, a mount endpoint) never goes
  in git, in any file, in any role. A committed variable name that embeds a
  hostname is half an address in git; name variables by role
  (`HOME_MEDIA_ROOT`), never by host.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/lake-conventions/` (now SKILL.md + 3 sidecars) | **TEMPLATE-COPY** | Level 0: copy whole, never edit locally, route fixes upstream. Replaces 1.0.0 wholesale. |
| 2 | `config/project.yaml` `project.scope` | **CUSTOMIZE** | Personal repos declare `scope: personal` under `project:`. Absent means work; home storage stays closed. |
| 3 | `.env.example` `HOME_*` names | **PATCH** | Names with placeholder values only. Real values go in `.env` per machine, which is never committed. |
| 4 | `machines.<host>.references.home_storage` | **CONDITIONAL** | Only if the machine has a local topology doc; a docs pointer is allowed in the roster, a data root is not. |

### Action required (personal repos only)

1. Re-copy the skill from the hub and verify:

```bash
cp -r ~/projects/github/tacsop/.claude/skills/lake-conventions .claude/skills/
diff -r ~/projects/github/tacsop/.claude/skills/lake-conventions .claude/skills/lake-conventions && echo identical
```

2. Declare `scope: personal` under `project:` in `config/project.yaml`. The
   gate in `HOME-STORAGE.md` also requires the machine to be in the
   `machines:` roster with `personal` scope; an unknown machine is not a
   personal machine, so add the box first.
3. Add the role-named variables to `.env.example` with placeholder values and
   to `.env` with real ones. In code, read them with the required-variable
   loud-failure pattern in `HOME-STORAGE.md`. **Never an address default**:
   a fallback address in `os.environ.get` puts the address in git and trades
   a clear error for a network timeout.
4. Update the `CLAUDE.md` reference line and `CONTEXT.md` Reading Order entry
   to the two-audience wording in the skill's `ADOPTION.md` step 2.
5. Read the six paid-for rules in `HOME-STORAGE.md` before the first write.
   The two that bite hardest: never run an embedded database (SQLite, DuckDB,
   Kuzu, on-disk vector stores) against an SMB share, and treat a mirror with
   deletions as availability, not backup.

**Expected outcome**: the skill loads for storage work in both audiences; a
personal repo's code fails loudly when a `HOME_*` variable is unset; and no
committed file in the repo can name the storage host, because nothing needs to.

### What this entry does not do

- No preflight coverage. `scripts/lake_preflight.py` checks nothing about home
  storage and says so; a home-storage preflight waits until a real run defines
  what it must mirror.
- No authoritative reference repo. The lake has `dis-lakehouse`; home storage
  has only the skill and each machine's local topology doc, and the skill says
  so plainly rather than implying an authority that is not on any disk.
- No blessing of any share layout. Roles (corpus of record, store replicas,
  kept artifacts) are an example shape; the actual names are addresses and
  live with the machine.

### Rollback

Delete `HOME-STORAGE.md` (or re-copy the skill at 1.0.0), drop `project.scope`
from `config/project.yaml`, the `HOME_*` lines from `.env.example`, and any
`references.home_storage` roster line. Nothing else reads them.

### Files (tacsop)

```
.claude/skills/lake-conventions/HOME-STORAGE.md   (new sidecar)
.claude/skills/lake-conventions/SKILL.md          (1.1.0: routing paragraph, description)
.claude/skills/lake-conventions/ADOPTION.md       (two audiences; step 6)
config/project.yaml                               (project.scope documented; this box rostered)
.env.example                                      (HOME_* names, placeholder values)
.claude/skills/SKILLS_FRAMEWORK.md                (entry + tree)
.claude/README.md                                 (skills tree)
CONTEXT.md                                        (Reading Order entry 8)
docs/reviews/20260830_home_storage_proposal.md    (new: proposer)
docs/reviews/20260830_home_storage_review.md      (new: code-reviewer, GO-WITH-FIXES)
```

Hub verification: source material reviewed by proposer and code-reviewer in
parallel before writing; all eight fix items applied, including replacing the
source doc's address-default env pattern, which violated this entry's own
boundary line. 269 tests passing; no code changed.

---

## 2026-08-29: Machine Identity + Lake Conventions (work repos)

Two parts. **Part 1 is universal**: every repo learns which machine it is running
on. **Part 2 is for work-remote repos only** and points them at the lakehouse SOP,
with a skill and a preflight for the repos that write to the lake.

Audience: Part 1, every downstream repo. Part 2, only repos whose git remote is a
work host. If your remote is `github.com`, take Part 1 and skip Part 2 entirely.

Reversible: both parts are additive. Rollback for each is below.

Credit: Part 2's skill is `launch-control`'s. It wrote `lake-conventions` 1.0.0 on
2026-07-27, the hub never knew, and this cycle harvests it. The dev/prod section is
drawn from what that repo learned by writing to the production bucket for five days.

### Part 1: Machine identity

Every machine distinction in this fleet has been prose written by whoever was at the
keyboard. No config key, no env var, no roster column, no session-doc field. On
2026-08-28 two boxes numbered the same WHETSTONE window independently and collided,
because neither could name itself.

A machine cannot be a config dimension until it is a name.

#### Adoption-Mode Table (Part 1)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `config/project.yaml` `machines:` block | **CUSTOMIZE** | Add only the hosts this repo is cloned on. Keep the `unknown` entry verbatim. |
| 2 | `src/<pkg>/utils/machine.py` | **TEMPLATE-COPY** | Rename the package in the import. No other repo-specific content. |
| 3 | `tests/unit/test_machine.py` | **TEMPLATE-COPY** | Same rename. |
| 4 | `.claude/commands/session-start.md` Step 1.5 | **PATCH** | New step plus one line in the Step 5 summary. |

#### Action required (Part 1)

1. **Add the roster** to `config/project.yaml`, above `paths:`:

```yaml
machines:
  <your-hostname>:
    role: workstation
    scope: [work, personal]
    references: {}
  unknown:
    role: unspecified
    scope: [personal]
    references: {}
```

   Get the hostname from `hostname`. **No usernames anywhere in this block.**
   Per-user namespaces are derived from `$USER` at runtime. A committed username
   means a config edit per operator, which is where `launch-control` ended up.

2. **Copy the module and its test**, fixing the package name in the import:

```bash
cp <hub>/src/myproject/utils/machine.py src/<your-pkg>/utils/
cp <hub>/tests/unit/test_machine.py tests/unit/
pytest tests/unit/test_machine.py
```

3. **Add Step 1.5 to `.claude/commands/session-start.md`**, before Step 2:

```markdown
## Step 1.5: Identify the Machine

    .venv/bin/python -m <pkg-path>.utils.machine

Prints one line. Report it. If the host is not in the roster, say so and offer
to add it. Do not add it silently.
```

   Then add `**Machine**` as item 1 of the Step 5 summary list and renumber.

**Expected outcome**: `/session-start` opens by naming the box. An unlisted host
prints its own name and says it is not in the roster. It never errors.

**Why committed rather than a per-machine dotfile.** A dotfile avoids drift across
repos and would also leave the fleet with no written record of its own members,
which is the open problem: discovery is per-machine and no participant sees the
whole fleet. A roster in version control is the first artifact about a machine that
survives that machine being switched off. The duplication is real, bounded, and the
price of the fleet being able to describe itself.

### Part 2: Lake conventions, and the reference SOP

**Work repos only.**

`dis-lakehouse` is the standard operating procedure for sharing data to the lake at
work. Clone it to `~/projects/gitlab/dis-data/dis-lakehouse` on every work machine.
It is the authority on bucket tiers, path grammars, file formats, and the metadata
contract. **Work repos that touch the lake must reference it rather than restating
it**, because it moves and a copy does not.

#### Adoption-Mode Table (Part 2)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 5 | `dis-lakehouse` clone | **CUSTOMIZE** | Clone once per work machine. Record its path in the `machines:` roster under `references.lakehouse`. |
| 6 | `.claude/skills/lake-conventions/` (SKILL.md, PREFLIGHT.md, ADOPTION.md) | **TEMPLATE-COPY** | Level 0: copy whole, never edit locally, route fixes upstream. |
| 7 | `CLAUDE.md` reference line | **PATCH** | One paragraph naming the skill and the reference repo. |
| 8 | `CONTEXT.md` Reading Order | **PATCH** | One numbered entry. |
| 9 | `scripts/lake_preflight.py` + its test | **CONDITIONAL** | Only for repos that WRITE to the lake. Skip for read-only consumers. |

#### Action required (Part 2)

1. **Clone the reference repo** on this machine and record the path:

```yaml
machines:
  <your-hostname>:
    references:
      lakehouse: ~/projects/gitlab/dis-data/dis-lakehouse
```

2. **Copy the skill** and verify it landed clean:

```bash
cp -r <hub>/.claude/skills/lake-conventions .claude/skills/
diff -r <hub>/.claude/skills/lake-conventions .claude/skills/lake-conventions && echo identical
```

3. **Point something at it.** A skill nothing references is a skill nobody loads.
   Add to `CLAUDE.md`:

> Data going to or coming from the lake follows `.claude/skills/lake-conventions/`.
> The authoritative source is the `dis-lakehouse` repo, on work machines at the path
> in `config/project.yaml` under `machines.<host>.references.lakehouse`.

   Add a matching line to the `CONTEXT.md` Reading Order.

4. **If the repo writes to the lake**, copy the preflight and run it once:

```bash
cp <hub>/scripts/lake_preflight.py scripts/
cp <hub>/tests/unit/test_lake_preflight.py tests/unit/
python scripts/lake_preflight.py --target dev
```

   **Expect a nonzero first result.** Most repos have no credentials in the shell
   and have never declared their legs. Read every line before wiring it into
   anything. Do not add a check whose output you have not read.

**Expected outcome**: the skill loads by description, the preflight refuses a bare
invocation, and a partially threaded chain is named before it runs rather than
found in the lake afterwards.

### The evidence this cycle is built on

`launch-control` threaded its `--lake-profile` flag through the engine and stage1
but not stage2. One process in the chain loaded production config while its siblings
ran in dev. Nothing errored. It wrote to the live `staging` bucket for five days and
was caught only by someone inspecting the lake by hand. The same class of failure
recurred a month later in a different driver.

That is why `lake_preflight.py` takes the legs and checks each one, and why a bare
invocation is an error rather than a default. In that repo, bare meant production in
every entry point but one.

Separately, and worth knowing before anyone stores a large local cache: 713 GB of
uncontrolled cache once filled a shared work host to zero bytes free and locked a
colleague out of the box.

### A conflict this cycle does not resolve

`launch-control`'s `CONTEXT.md` and its local `configuration-management` sidecar both
list profile layers as an anti-pattern that "will fail code review". Its shipped
`lake_config.py` implements exactly that, with a deep merge. The anti-rule descends
from this hub's own `configuration-management` skill.

This entry blesses no profile mechanism. It says only that the target must be named
explicitly at every entry point and that an unknown name is an error. How a repo
stores its targets is its own call until the hub decides. Whoever reconciles the
anti-rule should do it as an ADR, not in passing.

### Rollback

Part 1: delete the `machines:` block, `machine.py`, its test, and Step 1.5. Nothing
else reads them.

Part 2: delete `.claude/skills/lake-conventions/`, `scripts/lake_preflight.py` and
its test, and the `CLAUDE.md` and `CONTEXT.md` lines. Keep the `machines:` block; it
is useful on its own.

### Files (tacsop)

```
config/project.yaml                              (machines: roster)
src/myproject/utils/machine.py                   (new: resolve_machine, describe)
tests/unit/test_machine.py                       (new: 6 tests)
scripts/lake_preflight.py                        (new: 6 checks, main(argv))
tests/unit/test_lake_preflight.py                (new: 24 tests)
.claude/skills/lake-conventions/SKILL.md         (new: harvested, generalized)
.claude/skills/lake-conventions/PREFLIGHT.md     (new)
.claude/skills/lake-conventions/ADOPTION.md      (new)
.claude/commands/session-start.md                (Step 1.5; summary item 1)
.claude/skills/SKILLS_FRAMEWORK.md               (skill block; inventory tree)
.claude/README.md                                (skills tree)
CONTEXT.md                                       (Reading Order entry 8)
```

Hub verification: 270 tests passing, up from 240. Preflight run on `titanx` reports
the reference repo present and 7 days old, and correctly names the unthreaded leg in
a three-leg chain.

---

## 2026-08-27: Figure Style Doctrine (designing-clear-data-displays) + Research Tools + Audit-Hook Fallback

Three parts, each independently adoptable through its own table. **Part 1 is the
headline**: a Level 0 skill for data displays, the twin of `writing-simple-and-direct`,
built downstream in `stx-server` on 2026-08-27 and copied into the hub whole. Parts 2
and 3 are two small fixes the same repo routed upstream. Audience: every downstream repo;
Part 2 has one stated opt-out. All three are additive; nothing breaks.

Credit: `stx-server` built the skill (proposal, adversarial challenge, 26 numbered lead
decisions, two gate reviews, an outside feedback round; 34 Tufte quotations verified by
fetch) to settle a label-collision bug on a field map, then measured the fix in a headless
browser: 12 collisions before, 0 after, font unchanged. The hub's harvest of that repo's
eight sessions is `docs/reviews/20260827_stx_server_lessons_harvest.md`.

### Part 1: Figure Style, the `designing-clear-data-displays` skill (1.1.0)

Every chart, figure, map, table, or data-bearing layout now follows eight rules, the way
every prose artifact follows the writing kernel:

1. Show the data; erase ink that carries none, within reason.
2. Label the data where it lives; a key the eye must decode fails.
3. Make every distinction as subtle as it can be and still be seen.
4. Two marks too close make a third; move one, do not shrink both.
5. Show the effect at its true size: lie factor between 0.95 and 1.05.
6. Answer "compared to what?"; small multiples over one lonely chart.
7. Document the display: title, source, units, scale on the figure.
8. Content counts most: simple design, intense content.

Before the eight: could a table or a sentence carry these numbers? Under about twenty,
a table usually does. The skill is Tufte's material as named rules with sources and
tests, not a persona: `RULES.md` expands each rule with the failure it counters, its
source (primary or secondary, marked), and the test that catches it; `EXAMPLES.md` gives
six generic before/after pairs including the one that grows (documentation is data-ink);
`REVIEWING.md` is a five-pass review protocol with a finding format that requires a
redraw; `ADOPTION.md` is the install procedure below.

Two boundary conditions, restated so no consumer over-applies the rules:

- **Grandfathering**: adoption triggers no sweep. A figure a change touches, or a queued
  task names, gets the full pass order; a display the app still renders is not a record.
- **UX rules outrank style**: a repo's own UX or accessibility rules can require a less
  dense display, a larger label, or a sentence in place of a table. State the override in
  CLAUDE.md, the pillars, or the plan's decision table; do not ignore the rule. The skill
  governs only how the ink goes. (`stx-server` states its Kid-First override in one
  sentence under the kernel; copy that shape.)

#### Adoption-Mode Table (Part 1)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/designing-clear-data-displays/` (SKILL.md + `RULES.md`, `EXAMPLES.md`, `REVIEWING.md`, `ADOPTION.md`) | **TEMPLATE-COPY** | All five files, 409 lines, no repo names. Level 0: copy, never edit locally; route fixes upstream. |
| 2 | `CLAUDE.md` Figure Style section | **PATCH** | Paste the block in `ADOPTION.md` step 1 beside Prose Style. Add one sentence naming your UX override if you have one. |
| 3 | `.claude/agents/code-reviewer.md` | **PATCH** | One checklist line beside the prose line (`ADOPTION.md` step 2). |
| 4 | `.claude/skills/SKILLS_FRAMEWORK.md`, `.claude/README.md` | **PATCH** | Index entry and tree line (`ADOPTION.md` step 3). While there: the description rule now reads "one to three sentences" (was "one"; two shipped skills carry three). |
| 5 | `.claude/skills/writing-simple-and-direct/SKILL.md` | **TEMPLATE-COPY** (1.0.1) or **PATCH** | One scope sentence: a chart that could be a table or a sentence is the figure skill's pre-question, not the prose skill's tokens to cut. Copy the file, or add the sentence after "Never cut a required section to save tokens." and bump the version. |
| 6 | A headless-browser layout probe | **OPTIONAL, LATER** | `ADOPTION.md` step 4. No dependency today; the seam exists. |

#### Action required (Part 1)

1. Copy the skill directory from the hub:
   ```bash
   cp -r ~/projects/github/tacsop/.claude/skills/designing-clear-data-displays .claude/skills/
   diff -r ~/projects/github/tacsop/.claude/skills/designing-clear-data-displays .claude/skills/designing-clear-data-displays && echo identical
   ```
2. Open `.claude/skills/designing-clear-data-displays/ADOPTION.md` and run its steps 1
   to 3: the CLAUDE.md block, the reviewer line, the two index entries.
3. If your repo has a UX or accessibility rule that outranks density, add one sentence
   under the CLAUDE.md block naming it as a decided trade-off.
4. Copy `writing-simple-and-direct/SKILL.md` (1.0.1) from the hub, or add the one scope
   sentence by hand.
5. Do not sweep existing figures. The next change that touches one gets the review.

Expected outcome: the code reviewer, on the next change that draws anything, produces
findings in the `REVIEWING.md` format (severity, rule, element by coordinate or selector,
concrete redraw). A finding without a redraw is a complaint, not a finding.

### Part 2: Research tools on the two Level 0 reasoning agents

`proposer` and `code-reviewer` gain `WebSearch, WebFetch` in their `tools:` lines so a
proposal can cite a source it fetched and a challenge can re-fetch it. The Level 0 rule
(keep them unchanged; they "should not accumulate project-specific knowledge")
guards knowledge, not capability; `.claude/README.md` now says so. First use: every
quotation in the Tufte skill traces to a fetched page or names the secondary source that
carries it, and the proposer left two rules out rather than invent their wording. A
ledger that excludes is worth more than one that fills in.

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 7 | `.claude/agents/proposer.md`, `.claude/agents/code-reviewer.md` | **PATCH** | `tools: Read, Write, Edit, Grep, Glob, Bash, WebSearch, WebFetch` |
| 8 | `.claude/README.md` Level 0 paragraph | **PATCH** | The capability-versus-knowledge sentence, or copy the hub paragraph. |

Action required: edit the two `tools:` lines. Skip this part if your repo forbids
network access from agents; the skill in Part 1 does not depend on it.

### Part 3: Audit hook import-grep fallback

The shift-left audit hook looked for a test partner only by name
(`tests/**/test_<module>.py`). A repo that names its suites by feature
(`test_demo.py` exercising `app.main`) logged 27 false `MISSING_TEST` lines in one
execution-phase, and noise that large trains everyone to ignore the log. After the name
lookup misses, the hook now greps `tests/**/test_*.py` for an import of the module
(`from pkg.mod import`, `import pkg.mod`, or `from pkg import mod`) before logging. It
still never blocks and still exits 0 on every path.

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 9 | `.claude/hooks/post-tool-shift-left-audit.sh` | **TEMPLATE-COPY** then re-glob, or **PATCH** | If your copy is otherwise unpatched: copy the hub file and change `src/myproject/` to your package on the `case` line (`scripts/adopt_doctrine.py` does this substitution). If you patched it: port the one `if [ -z "$test_partners" ]` block that precedes the `MISSING_TEST` branch. Keep the executable bit: `git update-index --chmod=+x`. |
| 10 | `.claude/skills/shift-left-testing/ENFORCEMENT.md` | **TEMPLATE-COPY** | Step 4 and the limitations list describe the two-stage lookup. |
| 11 | `tests/unit/test_shift_left_hook.py` | **HUB-ONLY** | Nine tests (three behaviors) drive the hook with a JSON payload in a throwaway git repo. They assume `src/myproject/`; copy only if you change that path to your package. |

Action required:

1. Apply #9 and #10.
2. Verify from a shell (needs `jq` and `git`; replace `app/main.py` with a module you have, since the hook exits silently when the path's directory does not exist):
   ```bash
   printf '%s' '{"tool_name":"Edit","tool_input":{"file_path":"'"$PWD"'/src/app/main.py"}}' | bash .claude/hooks/post-tool-shift-left-audit.sh
   tail -1 .claude/audits/shift-left-violations.log
   ```
   A module that some `test_*.py` imports logs `OK_TEST_EXISTS` with that file as partner.

### Also fixed in the hub, mirror if you copied these files

- Running-prose em dashes in four template-copied docs (`docs/plans/CONOP-FORMAT.md`,
  `docs/plans/OPORD-FORMAT.md`, `docs/session-doc-format.md`, `.claude/README.md`):
  27 replaced per prose rule 8. Found by `stx-server`'s bootstrap audit, which could not
  fix hub copies locally without forking doctrine. TEMPLATE-COPY the four files if yours
  are unpatched; headings, table cells, and list-label separators were exempt and are
  untouched.
- `.claude/skills/shift-left-testing/SCRIPTS.md` line 3 no longer says "in this repo"
  about hub scripts.
- The hub's own skills trees (`.claude/README.md`, `SKILLS_FRAMEWORK.md`) listed six of
  nine Level 0 skills; both now match the directory. Check yours.

### Rollback

All three parts are additive and reversible by deletion. Part 1: remove the skill
directory, the CLAUDE.md section, the reviewer line, and the index entries; revert the
one sentence in the writing skill. Part 2: remove the two tool names. Part 3: restore
the prior hook (the name-only lookup is the `find` line that remains; delete the
fallback block). Nothing downstream depends on any of the three once removed.

### Files (tacsop)

```
.claude/skills/designing-clear-data-displays/SKILL.md          (1.1.0, copied whole from stx-server)
.claude/skills/designing-clear-data-displays/RULES.md
.claude/skills/designing-clear-data-displays/EXAMPLES.md
.claude/skills/designing-clear-data-displays/REVIEWING.md
.claude/skills/designing-clear-data-displays/ADOPTION.md
.claude/skills/writing-simple-and-direct/SKILL.md              (1.0.1: the hand-off sentence)
.claude/skills/SKILLS_FRAMEWORK.md                             (entry, tree, description rule)
.claude/skills/shift-left-testing/ENFORCEMENT.md               (step 4, limitations)
.claude/skills/shift-left-testing/SCRIPTS.md                   (line 3)
.claude/agents/code-reviewer.md                                (figure checklist line; tools)
.claude/agents/proposer.md                                     (tools)
.claude/hooks/post-tool-shift-left-audit.sh                    (import-grep fallback)
.claude/README.md                                              (skills tree; Level 0 paragraph; 3 dashes)
CLAUDE.md                                                      (Figure Style section)
docs/plans/CONOP-FORMAT.md                                     (9 dashes)
docs/plans/OPORD-FORMAT.md                                     (9 dashes)
docs/session-doc-format.md                                     (6 dashes)
docs/reviews/20260827_stx_server_lessons_harvest.md            (new: 33 lessons with provenance)
tests/unit/test_shift_left_hook.py                             (new: 9 tests, first written failing)
CHANGELOG.md
```

Hub verification: 278 tests passing (269 + 9 hook tests), `bash -n` clean on the hook,
skill bundle byte-identical to `stx-server` at its `307d195`.

## 2026-08-21: Knowledge-Graph Traversal — Walk the Link Graph Before You Grep

Your docs already form a graph. Session docs declare typed edges (`Follows`, `Documents`,
`Implements`, `References`, `Completes`, `Requires`, `Cites`), every doc names others by
link or bare path, and `CONTEXT.md` hand-maintains a Reading Order. Keyword search finds
words. Traversal finds structure: where a rule came from, what depends on it, and what an
edit will break. This cycle ships the recipes for walking that graph, plus one
pre-commit-check that fails when the graph's references stop resolving.

**Audience: the subset of repos that use the typed session-doc header convention** from
`docs/session-doc-format.md` (propagated 2026-05-19). If your session docs do not carry
those headers, artifact 1 has nothing to walk. Artifacts 2 and 3 stand alone and apply to
any repo.

Three artifacts:

1. **`.claude/skills/traversing-the-knowledge-base/SKILL.md` (1.0.0)** — five traversals:
   lineage (walk `Follows` both directions), blast radius (inbound references before you
   edit a living doc), neighbors (outbound and inbound, never one alone), provenance (chase
   the path between two docs from both ends), and integrity. Carries an evidence-line
   convention and a falsifiable five-session success criterion so the skill can be retired
   on data rather than kept on sentiment.
2. **Pre-commit-check 5, reference integrity** — path-shaped references in the orientation
   surfaces must resolve. Expected output is empty; any `MISSING:` line is caught drift.
3. **Pre-commit-check 6, gate-surface separation** — gate surfaces (hooks, settings, the
   check definitions themselves) change in their own commit, never bundled with the work
   those gates judge. A gate and the thing it grades must not move together.

### Why this is doctrine

Cross-cutting and convention-bearing. It codifies how to navigate a corpus and how to prove
a reference still points at something, in any repo that keeps docs. It is not a utility
implementation; there is no code to install.

### The evidence

Check 5 was run against a downstream repo for the first time on 2026-08-21. It returned
**25 unresolved references, 20 of them in that repo's README**: documented quick-start
commands pointing at scripts and modules that a restructure had moved or deleted. The
README still read as authoritative. Nothing in that repo's workflow had been able to notice,
because no check had ever asked whether the paths resolved. That is the failure mode this
check exists to catch, and it caught it on first contact with a repo it was not written for.

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/traversing-the-knowledge-base/SKILL.md` | **CUSTOMIZE** | Recipes copy verbatim. The edge-count table and the five-session criterion are hub-specific numbers; recount for your corpus or delete the table. |
| 2 | Pre-commit-check 5 (reference integrity) | **CUSTOMIZE** | The surface list and the `docs/tasks.md` section range are repo-specific. See step 3; this is the step most likely to ship inert. |
| 3 | Pre-commit-check 6 (gate-surface separation) | **TEMPLATE-COPY** | The path regex matches the standard `.claude/` layout. Adjust only if your gate surfaces live elsewhere. |

### Action Required

1. **Copy the skill.** Create `.claude/skills/traversing-the-knowledge-base/` and copy
   `SKILL.md` from tacsop. Then correct two hub-specific things inside it: the edge-count
   snapshot table (recount against your corpus, or delete the table and keep the prose), and
   the five-session window dates in the success criterion.

2. **Point something at the skill.** A skill nothing references is a skill nobody loads. Add
   it to your `CLAUDE.md` skill list and to the `CONTEXT.md` Reading Order.

3. **Add check 5 to `.claude/commands/pcc.md`, then run it before you trust it.** Copy the
   block from tacsop's `pcc.md` §5 and make three edits:
   - **Drop tacsop's allowlist line for the three March decision-science paths.** It is a
     hub-local disposition and will silently hide real findings in your repo.
   - **Fix the `docs/tasks.md` section range.** The shipped `sed -n '/^## Active/,/^## Completed/p'`
     assumes headings named exactly `## Active` and `## Completed`. If your tasks file names
     them differently, `sed` matches the start prefix and then runs to end of file, silently
     scanning sections you meant to exclude. Print the range and eyeball it before wiring the
     check.
   - **Confirm the five orientation surfaces exist.** `cat` on a missing file is swallowed by
     `2>/dev/null`, so an absent `CONTEXT.md` costs you coverage with no error.

   Then run the block by hand. **Expect a nonzero first result.** Record that number as your
   baseline and either fix the references or allowlist them with a comment naming the
   disposition. Do not wire a check whose output you have not read.

4. **Add check 6 to `.claude/commands/pcc.md`.** Copy tacsop's §6 verbatim unless your gate
   surfaces sit outside `.claude/hooks/`, `.claude/settings.json`, and the check files.

5. **Record traversals when you run them.** One line in the session doc under Work Completed:
   `KB-graph: <traversal run> → <what it changed or confirmed>`. Without this line the skill
   cannot be evaluated and should be dropped at its window close.

### A warning this cycle is built on

In May 2026 the hub shipped an audit-hook glob that could not fire, because bash `case` does
not support `**`. A downstream repo found it during adoption, fixed it locally, and the fix
never came back upstream. Check 5 is the same class of artifact: a one-liner that looks
correct and can be inert. Step 3 asks you to run it by hand for that reason. **If it is wrong
in your repo, say so upstream.** A correction that stays local is a correction the rest of the
fleet pays for again.

### Rollback

Fully reversible, no migration. Delete `.claude/skills/traversing-the-knowledge-base/`, remove
the two check sections from `.claude/commands/pcc.md`, and drop the skill from `CLAUDE.md` and
`CONTEXT.md`. Nothing else reads them. Recorded `KB-graph:` lines in past session docs are
inert prose and can stay.

### Version Note

No tacsop version dependency. The skill is a single markdown file and the checks are shell
one-liners in a command file. Nothing here requires a specific `propagate_doctrine.py` or
`adopt_doctrine.py` version, and `adopt_doctrine.py` does not handle this cycle: all three
artifacts are CUSTOMIZE or need a by-hand read, so copy them yourself.

---

### Amendments (2026-08-22, from the `aar_ai_pipeline` field run)

Check 5 ran against a second foreign corpus, `aar_ai_pipeline` on its `dev` branch. It
reported **2 MISSING where the honest count is 6**, and the four it missed were in the same
CLAUDE.md table as the one it caught. The gap is the check's, not the repo's. Three
corrections and one new artifact follow. **If you took this entry before 2026-08-22, this
section is your delta.**

**Correction 1 (check 5): a reference to a directory is invisible to the check.** The regex
ends in `\.[A-Za-z0-9]{2,4}`, so it only matches paths carrying a file extension.
`aar_ai_pipeline`'s CLAUDE.md names five agent-infrastructure paths in one table:
`.claude/README.md`, `.claude/agents/`, `.claude/teams/`, `.claude/commands/`, and
`.claude/skills/`. All five are absent from the repo. Check 5 reported one. Add a second
pass for directory-shaped references:

```bash
{ cat CLAUDE.md CONTEXT.md README.md LANGUAGE.md .claude/README.md 2>/dev/null; } \
  | grep -oE '(docs|src|tests|config|scripts|\.claude|\.github)/[A-Za-z0-9_./-]*/' \
  | sort -u | while read -r p; do [ -d "$p" ] || echo "MISSING-DIR: $p"; done
```

**Correction 2 (check 5): every path resolves against the repo root, so a documented `cd`
breaks it.** `aar_ai_pipeline`'s task list carries
`cd graph_builder && ... python scripts/extract_performance_ratings.py`. The file exists, at
`graph_builder/scripts/extract_performance_ratings.py`. Check 5 called it MISSING. Same root
cause as the cross-repo false positive recorded upstream on 2026-08-21: the check has no
notion of a base directory. Treat a MISSING line drawn from a command example as suspect and
resolve it by hand before editing the doc it came from.

**Correction 3 (check 5): the shipped `sed` range failed again, in a second repo, silently.**
`aar_ai_pipeline` names its task sections `## Active Sprint`, `## Pending`, and
`## Recently Completed`. The shipped `/^## Active/,/^## Completed/p` matched the start prefix,
found no `## Completed`, and ran to end of file: **51 lines captured where the correct range
is 18**. Two foreign repos, two failures, no error raised in either. Step 3's by-hand run is
not optional, and this correction is the reason.

**New artifact 4: `.claude/` must be versioned somewhere, and there are two valid places.**

`aar_ai_pipeline` gitignores `.claude/` wholesale (its commit `1020a43`, 2026-03-23). A repo
shared with outside collaborators is often scoped deliberately to the deliverable, with
internal workflow tooling kept out of the shared tree. That is a reasonable call and this
cycle does not argue with it. What it does argue with is **ignoring `.claude/` and stopping
there**, because the directory then exists on exactly one machine and is backed up by nothing.

The cost is already banked in `aar_ai_pipeline`, and it is measurable. Its session doc
`20260326_upstream_doctrine_sync.md` records a doctrine-adoption session that created
`.claude/agents/proposer.md` and modified `.claude/commands/session-start.md`,
`.claude/commands/task.md`, `.claude/teams/feature-development.md`, and `.claude/README.md`.
The commit that session produced, `d31eea9`, contains **none of those five files**: it carries
`CLAUDE.md`, `config/project.yaml`, `tasks/todo.md`, `.gitignore`, three plans, and the
session doc. Across the entire history, only 6 `.claude/` paths ever existed, all commands,
all removed by `1020a43`. `agents/`, `teams/`, `skills/`, and `.claude/README.md` have never
been in the repository at any commit. The clone inspected on 2026-08-22 has no `.claude/` at
all. **The session doc is a record of work that the repository cannot produce.**

So the rule is not "track it in this repo". The rule is:

> **`.claude/` is source. It is reviewed, versioned, and recoverable, or it is lost. Choose
> where it is versioned; do not choose not to version it.**

**Mode A, track in-repo (default).** Track everything under `.claude/` except three paths:

```gitignore
.claude/agent-memory/        # per-machine agent state
.claude/settings.local.json  # per-user override; settings.json IS tracked
.claude/audits/              # hook-generated logs, regenerate on demand
```

This is what the hub does and has always done: tacsop tracks 51 files under `.claude/` and
ignores exactly those three. Same shape as the `.gitattributes` entry of 2026-06-28, a
practice the hub had shipped for months and never wrote down, so downstream never adopted it.

**Mode B, private sidecar (repos whose shared tree is scoped to the deliverable).** Keep
`.claude/` out of the shared repo and version it in its own private repository, cloned into
place:

```bash
git clone <private-remote> .claude     # .claude/ stays in the shared repo's .gitignore
```

The shared repo is unchanged and its ignore rule keeps doing its job. The sidecar carries its
own history, review, and backup. Discovery is unaffected: `propagate_doctrine.py` scans the
filesystem for `.claude/commands`, computes the consumer as `commands_dir.parent.parent`, and
never inspects git, so a sidecar clone at `.claude/` is discovered as the shared repo exactly
as an in-repo `.claude/` would be. The nested-repo filter does not fire, because the sidecar
is not itself a discovered consumer.

One consequence for check 5: in a Mode B repo, run it on a machine with the sidecar checked out. Without the sidecar the `.claude/` references in `CLAUDE.md` do not resolve and the check reports them as drift, which they are not.

Mode B has one failure mode worth a guard: the sidecar is invisible to the shared repo's
tooling, so nothing warns you when it is missing, stale, or unpushed. Add its status to
`/session-start`, and push it on the same cadence as the shared repo.

**Either mode satisfies this artifact. Neither is optional.** A repo in Mode B whose sidecar
does not exist yet is in the same position as `aar_ai_pipeline`: the ignore rule is doing its
job, and nothing is saving the directory it excludes.

### Amended Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 4 | `.claude/` versioning (Mode A in-repo, or Mode B private sidecar) | **CUSTOMIZE** | Pick the mode that fits your repo. Do it **first**; artifacts 1 through 3 write into `.claude/` and are unsaved in either mode until this is settled. |

### Amended Action Required

**Step 0 (new, do this before step 1).** Establish where your `.claude/` is versioned.

```bash
grep -n 'claude' .gitignore
git ls-files .claude | wc -l                    # in-repo tracking
git -C .claude rev-parse --is-inside-work-tree  # sidecar present?
```

If the ignore rule is present and both checks come back empty, every artifact in this cycle
would land in a directory nothing versions. Pick a mode:

*Mode A, track in-repo.* Replace a blanket `.claude/` ignore with the three-line block above,
then:

```bash
git add .claude && git status   # review the staged list; do not trust it
```

Read that list rather than committing it blind. `settings.local.json` stays ignored for a
reason, and a directory that has gone unversioned for months collects local-only files.

*Mode B, private sidecar.* Create the private repo, then clone it into place and leave the
shared repo's ignore rule alone:

```bash
git clone <private-remote> .claude
git -C .claude log --oneline -1   # confirm it is a real checkout, not an empty dir
```

**If `.claude/` already exists only on one machine, recover it before doing either.** That
machine holds the only copy. Archive it first, then adopt a mode:

```bash
tar czf ~/claude-backup-$(date +%F).tgz .claude   # run this on the machine that has it
```

**Step 3 is amended** by Corrections 1 through 3 above. Run the directory pass as well as the
file pass, fix your `sed` range against your own section headings, and hand-verify any
MISSING line that came from a command example before you believe it.

---

## 2026-08-03: Environment Doctrine — uv Replaces pip/venv/pyenv/conda (Drop-In)

**uv** (Astral, written in Rust) is now the environment engine for every repo in this
doctrine family: one tool for interpreters, virtual environments, and packages. This
cycle is the **drop-in** adoption level: command surfaces change, `pyproject.toml` does
not, and no lockfile appears. The uv-native level (`uv sync`, committed `uv.lock`,
`uv run`) is deliberately deferred to a later cycle and will get its own ADR; drop-in
is forward-compatible with it.

The doctrine in three rules:

1. **uv is the only environment engine.** `uv venv --managed-python` creates
   environments; `uv pip ...` does all package operations. Never `sudo pip`, never
   system pip.
2. **Venvs build on uv-managed interpreters.** Without `--managed-python`, `uv venv`
   grabs whatever Python it finds first on `PATH` (pyenv shim, conda, system). A venv
   symlinked into an incumbent's install dies with it; a managed interpreter survives.
3. **Incumbents are removed last.** conda/miniforge/pyenv come off a machine only
   after every venv built on their interpreters has been rebuilt and parity-tested.
   Removal first bricks every one of those venvs.

Why: measured on the hub (WSL2, warm cache), a full rebuild of the tacsop environment
with all extras took under 30 seconds including the interpreter download; the
`.[all]` install alone took 8 seconds where pip took minutes. The managed-interpreter
model also ends the class of breakage where a pyenv/conda removal or system Python
upgrade silently kills every venv on the machine (the hub found 5 of 9 sibling venvs
exposed this way).

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | uv itself | **MANUAL** | Per machine: `curl -LsSf https://astral.sh/uv/install.sh \| sh` (installs to `~/.local/bin`). |
| 2 | Your repo's `.venv` | **MANUAL** | Rebuild on a managed interpreter; parity-test (steps below). |
| 3 | `.claude/skills/python-venv-management/` (SKILL.md + 2 sidecars) | **TEMPLATE-COPY** | v3.0.0 rebuilt on uv; replaces v2.0.0 wholesale. Includes the incumbent-migration order and a new uv failure-mode table. |
| 4 | `.claude/skills/shift-left-testing/CI.md` | **TEMPLATE-COPY** | CI pattern moves from `actions/setup-python` + pip to `astral-sh/setup-uv` with built-in caching. If you PATCHed your copy, port the four uv hunks instead. |
| 5 | `CLAUDE.md` Environment Setup + Quick Commands | **PATCH** | Setup block becomes `uv python install` / `uv venv --managed-python` / `uv pip install -e ".[dev]"`. `.venv/bin/pytest` and `source .venv/bin/activate` are unchanged. |
| 6 | `README.md` / setup docs | **PATCH** | Same substitution as #5. |
| 7 | `config/project.yaml` | **PATCH** | `python.package_manager: "pip"` → `"uv"` (config is the source of truth; say what is true). |
| 8 | In-code install hints (`pip install -e '.[x]'` in error messages) | **PATCH** | Hub did this test-first: guard tests assert `match="uv pip install"`, then the message strings change. Copy the pattern if your guards are tested. |
| 9 | conda / miniforge / pyenv | **MANUAL, LAST** | Remove only after step 5 of the sequence below passes on every repo on that machine. |

### Action required (the migration sequence, per machine)

1. **Install uv** and confirm: `uv --version`.
2. **Map the blast radius** — every venv coupled to an incumbent interpreter. Find
   venvs by their `pyvenv.cfg` marker, never by directory name: a `.venv/`-only glob
   missed 5 of 10 venvs on the first machine migrated (alternate names like
   `.venv-training/` and bare `venv/`, plus repos outside the main projects
   directory).
   ```bash
   find ~/projects -maxdepth 4 -name pyvenv.cfg | while read c; do
     echo "$(dirname "$c"): $(grep ^home "$c")"
   done
   ```
   Any `home` resolving into `~/.pyenv/`, `~/miniforge3/`, `~/miniconda3/`, or
   `~/anaconda3/` is on the rebuild list. Record it.
3. **Per repo on the list**: record the current test pass count and freeze the old
   venv as insurance, then rebuild:
   ```bash
   .venv/bin/pip list --format=freeze > /tmp/<repo>.freeze.txt
   uv python install 3.12          # or the repo's pinned version
   uv venv --clear --managed-python
   uv pip install -e ".[dev]"      # plus the extras the repo actually uses
   .venv/bin/pytest                # parity: pass count must match the recorded one
   ```
   (`uv venv --clear` beats `rm -rf`: it refuses to replace a directory that is not
   actually a virtual environment.) A shortfall means the old venv held something the
   repo's spec never listed, not a uv defect. The first machine hit three classes:
   a package absent from `requirements.txt` (48 tests silently uncollected), an
   unbounded major (`mcp>=1.0` resolving to 2.0.0, which moved the imported API),
   and a documented editable install that had never actually worked. Diff the freeze
   against `uv pip list` to close the gap, then file the spec fix in that repo.
4. **Adopt the artifacts** (#3–#8 above) in the repo.
5. **Verify the machine is clean**: rerun the step-2 loop; nothing may resolve into an
   incumbent path.
6. **Remove the incumbents** — the only destructive step, which is why it is last:
   ```bash
   # pyenv
   rm -rf ~/.pyenv    # plus its init lines in ~/.bashrc / ~/.zshrc / ~/.profile
   # conda / miniforge
   conda init --reverse
   rm -rf ~/miniforge3 ~/miniconda3 ~/anaconda3
   ```

### Footguns found in the field

- **uv venvs do not bundle pip.** `.venv/bin/pip` does not exist. Grep your scripts,
  Makefiles, and hooks for `.venv/bin/pip` or in-venv `pip` calls and route them
  through `uv pip`. If a tool genuinely needs in-venv pip, `uv venv --seed`.
- **Do not commit `.python-version` yet.** uv reads it, but pyenv reads the same file
  and errors on specs it lacks. Commit it only when every machine cloning the repo is
  off pyenv.
- **`uv venv` without `--managed-python` recreates the coupling** this cycle exists to
  remove. The hub hit this on its first attempt: uv silently picked the pyenv shim.

### Rollback

Fully reversible until step 6. `python3 -m venv .venv` + `pip install -e ".[dev]"`
still works at any point before the incumbents are removed; after step 6, rollback
means reinstalling the incumbent, which is why step 5's verification gates it.

### Files (tacsop)

```
.claude/skills/python-venv-management/SKILL.md            (3.0.0, rewritten on uv)
.claude/skills/python-venv-management/SETUP.md            (rewritten: uv patterns, uv python, migration order)
.claude/skills/python-venv-management/TROUBLESHOOTING.md  (rewritten: uv failure modes)
.claude/skills/shift-left-testing/CI.md                   (setup-uv workflow, cache section, xdist install line)
CLAUDE.md                                                 (Environment Setup, Quick Commands)
README.md                                                 (setup block)
CONTEXT.md                                                (hard-rules line)
config/project.yaml                                       (package_manager: uv; stale numpy known-issue removed)
src/myproject/decision_science/scorer.py                  (install hint → uv pip)
src/myproject/decision_science/visualization.py           (install hint → uv pip)
tests/unit/test_scorer.py                                 (new pandas-guard test, uv hint asserted)
tests/unit/test_visualization.py                          (guard matches tightened to "uv pip install")
```

Hub verification: 269 tests passing on a uv-built venv over uv-managed CPython
3.12.13. Field verification (first machine, 2026-08-03): the `pyvenv.cfg` sweep found
10 venvs across 9 repos where the name-based glob saw 5; 8 rebuilt on managed
interpreters at exact test parity, 6,898 passing tests total; 2 torch/CUDA venvs
consciously deferred with saved freezes (one held an expired March nightly no tool
could reproduce). pyenv was then removed and every rebuilt suite re-verified green.

---

## 2026-07-20: NAME CHANGE (`utils` → `tacsop`) + Planning Doctrine + Writing & Testing Doctrine

One combined cycle in three parts, each independently adoptable via its own
adoption-mode table. **Part 1 is the breaking item and leads deliberately; read it
even if you defer the rest.** Part 2 (planning doctrine, 2026-07-17) and Part 3
(writing and testing doctrine + relicense, 2026-07-20) are fully additive.

---

### Part 1 — NAME CHANGE: upstream hub renamed `utils` → `tacsop` (BREAKING)

The upstream hub repository has been renamed from `utils` to **`tacsop`** (Tactical
Standing Operating Procedure — the document through which a headquarters publishes the
standing procedures its units operate by, and from which each unit derives its own
local SOP). The old name described a utility library; the new name describes what the
hub actually is: the doctrinal foundation for agent/team workflows and task escalation.
Full rationale and candidate names in
[`docs/adr/0002-rename-repository-to-tacsop.md`](adr/0002-rename-repository-to-tacsop.md).

New canonical locations:

- GitHub: `https://github.com/jhutchison0/tacsop` (old URLs redirect as long as the
  name `utils` is never reused — it will not be)
- Local convention: `~/projects/github/tacsop/`

Nothing inside the bundle changes behavior: the `myproject` package placeholder, hook
substitution, and settings merges are all unchanged. The only breaking edge is the
hardcoded default upstream path in copies of `scripts/adopt_doctrine.py`.

### Adoption-Mode Table (Part 1)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `scripts/adopt_doctrine.py` | **PATCH-COPY** | If your repo carries a copy from the 2026-05-19 bundle, its `DEFAULT_UPSTREAM` points at `~/projects/github/utils/`, which no longer exists after the local hub clone is renamed. Re-copy the current script from the hub, or edit the one line, or always pass `--upstream PATH`. |
| 2 | Local hub clone | **MANUAL** | Any machine with a clone of the hub needs a directory rename and remote update (steps below). |
| 3 | Historical docs/links | **NO ACTION** | Session docs, reviews, and old notifications that link `github.com/jhutchison0/utils` keep working via GitHub's rename redirect. Do not rewrite history. |

### Action required (Part 1)

1. On each machine with a local clone of the hub:
   ```bash
   mv ~/projects/github/utils ~/projects/github/tacsop
   cd ~/projects/github/tacsop
   git remote set-url origin https://github.com/jhutchison0/tacsop.git
   ```
2. If your repo carries `scripts/adopt_doctrine.py`, re-copy it from
   `~/projects/github/tacsop/scripts/adopt_doctrine.py` (its `DEFAULT_UPSTREAM` now
   points at the new path), or pass `--upstream ~/projects/github/tacsop` on every run.
3. If any CI job, mirror, or script of yours references the old GitHub URL directly,
   update it to `https://github.com/jhutchison0/tacsop` rather than trusting the
   redirect long-term.
4. Leave historical documents unchanged.

### Rollback (Part 1)

None needed. Taking no action costs nothing until you either (a) run a stale copy of
`adopt_doctrine.py` without `--upstream` after your local hub clone is renamed, or
(b) depend on the redirect from a context that resolves URLs strictly. Both are fixed
by the steps above at any later time.

---

### Part 2 — Planning Doctrine: plan-format standards, prowords, deep-modules (additive)

The task-escalation ladder (`/task`: task → task-condition-standard → concept-of-
operations → operations-order) has always specified tasks to a known standard (TCS),
but the two plan-document levels above it had no format standard at all. Two pinned
schemas now exist, following the `docs/adr/ADR-FORMAT.md` house pattern:
`docs/plans/CONOP-FORMAT.md` (concept-of-operations: where design decisions get
debated) and `docs/plans/OPORD-FORMAT.md` (operations-order: the execution form of a
decided strategy, five-paragraph, checkpointed).

The formats were validated against your history before shipping. A four-repo
retrospective (magic-movies, swimming-analytics, elephant-graveyard, tactics-game)
mined 20 multi-session churn episodes, classified with an explicit hindsight-bias
guard: 6 preventable-by-planning, 10 mixed, 3 discovery-priced-in, 1 pure process.
The dominant failure shape everywhere: **a load-bearing assumption with no falsifier
and no kill-criterion**. Second place: **named risks with toothless mitigations**
("we'll add a test later"). The formats' hardening targets exactly these:

- **Assumptions table** — every load-bearing assumption carries its cheapest
  empirical falsifier, its blast radius if wrong, and a kill-criterion.
- **Validate before detailing** — the falsifier runs before dependent
  execution-phases are authored in detail.
- **Execution-phase order derives from the stated dependency chain** — if the plan
  names a source of truth, phase 1 secures it.
- **Gating-metric calibration** — a metric may not gate work until it rank-orders
  known-good above known-bad references.
- **First-contact rule** — the earliest feasible checkpoint runs against the real
  target (real payloads, real hardware, real platform).
- **Checkpoints are commit-gates with a named owner** — a phase is not closed until
  its verifying commit exists.
- **Mid-phase halt** — a live finding that invalidates a phase's precondition halts
  the phase; it outranks the plan's momentum.
- **Terminal statuses + append-only lifecycle** — every plan ends Rejected,
  Complete, or Superseded; approved plans change only by dated amendment.

### Files (Part 2, tacsop)

```
docs/plans/CONOP-FORMAT.md                        (new)
docs/plans/OPORD-FORMAT.md                        (new)
.claude/commands/task.md                          (promote wiring, template pointers, Prowords section)
CLAUDE.md                                         (deep-modules sentence in Simplicity First)
.claude/agents/python-prototyper.md               (Step 4d interface check)
docs/reviews/20260717_planning_retrospective_*.md (evidence, reference-only)
```

### Adoption-Mode Table (Part 2)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `docs/plans/CONOP-FORMAT.md` | **TEMPLATE-COPY** | Copy verbatim into your `docs/plans/`. Existing plans are grandfathered — do not rename or restructure them. |
| 2 | `docs/plans/OPORD-FORMAT.md` | **TEMPLATE-COPY** | Copy verbatim. Co-dependent with #1 and #3. |
| 3 | `.claude/commands/task.md` changes | **CUSTOMIZE** | Merge three additions into your copy (exact lines below). Includes the proword convention, which the format files' naming scheme (`conop_<PROWORD>_<slug>.md`) requires. |
| 4 | Deep-modules discipline (`CLAUDE.md`) | **CUSTOMIZE** | One sentence merged into your Simplicity First principle (below). Independent of #1–3; skip cleanly if unwanted. |
| 5 | `python-prototyper.md` Step 4d | **CONDITIONAL** | Only if your repo carries this agent. Copy Step 4d from tacsop's file. |
| 6 | Retrospective reports | **NO ACTION** | Read the one about your repo (table below) — the evidence is your own session docs. |

### Action required (Part 2)

1. Copy `docs/plans/CONOP-FORMAT.md` and `docs/plans/OPORD-FORMAT.md` from tacsop
   into your `docs/plans/` (create the directory if absent).
2. In your `.claude/commands/task.md`, merge:
   - Under the `promote` subcommand, replace
     `- If the user agrees, create a skeleton document in docs/plans/`
     with:
     ```
     - If the user agrees, create a skeleton document in `docs/plans/` using the template in `docs/plans/CONOP-FORMAT.md` (or `docs/plans/OPORD-FORMAT.md`)
     - The plan must exist and reach Approved **before** its first wave launches — a plan written after the build documents, it does not plan
     - Every exit/kill-criterion in the plan carries a named owner; an ownerless criterion defers itself indefinitely
     ```
   - Append to the Level 3 and Level 4 **Format** lines respectively:
     `Template and section standard: docs/plans/CONOP-FORMAT.md.` /
     `Template and section standard: docs/plans/OPORD-FORMAT.md.`
   - If your copy predates the proword convention (no `## Prowords` section), copy
     that whole section from tacsop's `task.md`.
3. (Optional, #4) Append to your CLAUDE.md Simplicity First principle:
   > Prefer deep modules — small interfaces hiding meaningful implementation — over
   > shallow ones; before declaring an interface done, ask whether each parameter is
   > load-bearing or whether the function could derive it from one it already has.
4. (Conditional, #5) If you carry `python-prototyper.md`, copy Step 4d (the
   10-second load-bearing-parameter check after GREEN) from tacsop's file.
5. Read your repo's retrospective report — the format additions cite your own
   sessions as evidence:

   | Repo | Report |
   |---|---|
   | magic-movies | `tacsop/docs/reviews/20260717_planning_retrospective_magic_movies.md` |
   | swimming-analytics | `tacsop/docs/reviews/20260717_planning_retrospective_swimming_analytics.md` |
   | elephant-graveyard | `tacsop/docs/reviews/20260717_planning_retrospective_elephant_graveyard.md` |
   | tactics-game | `tacsop/docs/reviews/20260717_planning_retrospective_tactics_game.md` |
   | (all others) | Skim any report's SUMMARY — the failure shapes are general. |

### Rollback (Part 2)

Everything in Part 2 is additive. Delete the two FORMAT files, revert the `task.md`
merge, and drop the CLAUDE.md sentence to return to prior state; no artifact
changes runtime behavior. Existing plans are untouched either way.

---

### Part 3 — Writing & Testing Doctrine: prose-style skill, property-based testing, Apache-2.0 relicense (additive)

Three additions authored 2026-07-19/20, each validated in the hub before shipping.

**Writing style.** A new Level 0 skill, `writing-simple-and-direct` (v1.0.0, five
files), pins the house prose style: eight kernel rules distilled from Barzun's
*Simple and Direct*, each with a test that catches its violation; six before/after
example pairs; a four-pass review protocol for prose artifacts; and a per-repo
adoption guide. The kernel also lands as a CLAUDE.md "Prose Style" section and the
cruft-word list as a LANGUAGE.md section; the skill's `ADOPTION.md` walks through
both plus a one-line code-reviewer checklist addition. Before shipping, the entire
hub corpus was swept to comply (~150 edits across 31 files, verification and flags
in `docs/reviews/20260719_writing_style_sweep.md`), so the files you copy are their
own exemplars. Two boundary conditions, restated from `ADOPTION.md` so nobody
over-applies the rules: existing docs are grandfathered (session docs and reviews
are records; leave them), and document schemas outrank style (never cut a required
section to save tokens).

**Testing depth.** `shift-left-testing` goes 2.0.0 → 2.1.0 with four sidecars:
`PROPERTY-BASED.md` (invariant testing with Hypothesis), `NUMERIC.md` (float
tolerances, numpy/pandas assertions, injectable randomness, stochastic code),
`REGRESSION.md` (characterization pins for legacy code, golden files, the bless
workflow), and `SCRIPTS.md` (testing CLIs and filesystem scripts, dry-run as a
contract, widening the audit-hook perimeter to `scripts/`). Validated by use: the
hub's first property suite (`tests/unit/test_from_yaml_properties.py`, five tests)
closed a standing decision-science test gap, and strategy design alone surfaced a
real crash bug (Known Issue below). That is the sidecar doing exactly what it
promises before it ever left the building.

**License.** The hub relicensed from GPL v3 to Apache-2.0. The hub had never been
distributed, so no copyleft obligations ever attached; the sole author relicensed
cleanly. Template content you copy from the hub is now Apache-2.0: attribution and
license retention (§4) instead of copyleft, plus an explicit patent grant.

### Adoption-Mode Table (Part 3)

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/writing-simple-and-direct/` (5 files) | **TEMPLATE-COPY** | Copy the directory, then run its `ADOPTION.md`: CLAUDE.md kernel block, LANGUAGE.md cruft list, code-reviewer checklist line. Applies without adaptation. |
| 2 | `.claude/skills/shift-left-testing/` 2.1.0 | **TEMPLATE-COPY** | Copy the four new sidecars plus the updated `SKILL.md` (new sidecar index, `tests/golden/` + `tests/scripts/` in the layout). Fully additive over 2.0.0. |
| 3 | Property-testing plumbing | **PATCH-COPY** | `hypothesis>=6.0` in dev extras; `.hypothesis/` in `.gitignore`; the profile block from `tests/conftest.py` (50 examples locally, 300 in CI, switched by the `CI` env var). Needed only when you write your first property test. |
| 4 | Copies of other Level 0 skills | **NO ACTION** (or refresh) | A style-only sweep touched every skill file; meaning is unchanged. Refresh copies whenever convenient. |
| 5 | `LICENSE` | **MANUAL** | Informational for repos with their own license. If you copied the hub's old GPL stub verbatim, replace it (with the new Apache-2.0 text or your own choice). |

### Known Issue (repos carrying `decision_science`)

`value_functions.exponential()` raises `ZeroDivisionError` for nonzero `|rate|`
below ~2.2e-16, where `1 - e^(-rate)` rounds to exactly 0.0. The input satisfies
the documented contract ("rate must be nonzero"); the crash is real. Repro:
`exponential(50.0, low=0.0, high=100.0, rate=1e-17)`. Found during property-test
strategy design, 2026-07-20. The upstream fix is pending a design call (extend the
zero guard vs. fall back to linear); until it ships, avoid effectively-zero rates.

### Rollback (Part 3)

Everything is additive or informational. Delete the skill directory and revert the
CLAUDE.md, LANGUAGE.md, and code-reviewer additions to drop the style doctrine.
Delete the four sidecars and re-copy the prior `SKILL.md` to return shift-left-testing
to 2.0.0. The relicense requires no downstream action at all.

---

## 2026-06-28: Line-Ending Guard — `.gitattributes` as Doctrine

`utils` has shipped a `.gitattributes` (`* text=auto eol=lf` + explicit text/binary
rules) for a while, but it was never recorded as doctrine, so most downstream repos
never adopted it. The gap surfaced concretely when `magic-movies` — developed across
both Windows and WSL — accumulated a phantom "uncommitted change" of 948 insertions /
948 deletions that was **pure CRLF↔LF churn**, not real work: `core.autocrlf` was unset
and no `.gitattributes` existed, so git saw every line as modified each time the tree
bounced between platforms.

This entry records `.gitattributes` as a propagatable artifact and the one-time
renormalization step that should accompany it.

### Files (utils — already present, now recorded as doctrine)

```
.gitattributes
```

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.gitattributes` | **TEMPLATE-COPY** | Copy `utils/.gitattributes` verbatim. Extend the binary list if your repo tracks asset types not already covered (`*.mp4`, `*.wasm`, `*.ttf`, etc.) — `text=auto` auto-detects binaries, but explicit rules are belt-and-braces. |

### Action required

1. Copy `utils/.gitattributes` into your repo root.
2. Renormalize existing files so the working tree and index agree with the new rules:
   ```bash
   git add .gitattributes
   git add --renormalize .
   git status        # review — only files currently committed with CRLF should change
   git commit -m "[infra] Add .gitattributes — normalize line endings to LF (CRLF guard)"
   ```
   The renormalize diff is usually small (the few files that happened to be committed with
   CRLF). If it is unexpectedly large, inspect before committing — a misdetected binary is
   the thing to rule out.
3. Verify `core.autocrlf` is not fighting the attributes: with `.gitattributes` present,
   `eol=lf` wins regardless of the local `core.autocrlf` setting, so no per-machine config
   is required.

### Why this matters cross-platform

The failure mode is silent: nothing errors, but every Windows↔Linux hop produces a
full-file "change" that masks real diffs, pollutes `git status`, and can swallow genuine
edits in the noise (as nearly happened in `magic-movies`). The `.gitattributes` guard makes
LF the single source of truth in the repo; platforms check out and commit through it
transparently.

### Rollback

`.gitattributes` is inert to delete — remove the file to revert to platform-default
behavior. Any renormalization commit is a normal content commit and can be reverted like
any other.

---

## 2026-06-28: Branching Doctrine — Short-Lived Topic Branches by Work Shape

A new skill codifies the branching policy that emerged from MEGAN's CONOP-002 §4.2
retrospective: **branch on the shape of the work, not on a permanent partition of the
codebase.** This replaces the older "one permanent branch per domain" convention
(`dev-safety`, `dev-ui`, `dev-perception`, …), which forced constant resyncing against
`main` for no review benefit.

### Files added (utils)

```
.claude/skills/using-topic-branches/SKILL.md
```

### Files changed (utils)

```
CLAUDE.md   (new "Branching" Development Principle, references the skill)
```

### The policy

- **Lead-only doc / ADR / small-refactor work** → land directly on `main`. No branch
  overhead where there is no audit gate and no parallel contributors.
- **Team-deployed or multi-agent code work with an audit gate** → a short-lived
  `topic/<scope>-<slug>` branch, created at the start, merged via merge-commit at the gate,
  and **deleted local + origin immediately after merge**. Lifetime: hours to one session.
- **Parallel contributors on independent files within one task** → share the same topic
  branch (file ownership prevents conflict); do not split per-contributor.

The skill also includes an **auditing standing branches** procedure — classify every
non-`main` branch by its `ahead`/`behind` count vs `origin/main`, and act by `ahead` only
(`ahead==0` → safe delete; `ahead>0, behind==0` → main is behind, merge then delete;
diverged → investigate before deciding). **Never delete a branch on `behind` alone.**

### Adoption-Mode Table

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `.claude/skills/using-topic-branches/` | **TEMPLATE-COPY** | Skill mechanics are universal — copy the directory verbatim. The policy is git-workflow doctrine, not project-specific. |
| 2 | `CLAUDE.md` "Branching" principle | **TEMPLATE-COPY** | Copy the wording template into your Development Principles section. No path substitution needed (the skill path is the same in every repo). |

### Action required

1. Copy `.claude/skills/using-topic-branches/` verbatim into your repo.
2. Add the "Branching" Development Principle to your `CLAUDE.md` (wording template in the
   utils CLAUDE.md).
3. **Audit your own standing branches** with the procedure in the skill. Retire fully-merged
   branches; merge-then-delete any branch `main` is behind; investigate diverged branches
   before touching them.

### Rollback

The skill is docs only — no code consumes it. Delete the directory and revert the CLAUDE.md
principle to remove it. Adopting it changes no existing branches; it only changes how new
work is branched going forward.

---

## 2026-05-29: Windows-Portability Patch

A small, bug-fix-only follow-up to the 2026-05-19 cycle. `heimdall-darkroom` adopted the cycle on 2026-05-28 as the first Windows-native downstream and surfaced three Windows-only failure modes in artifacts shipped by that propagation. All three are patched in this entry; no new doctrine, no new artifacts.

**Adoption mode for downstreams**: PATCH-COPY. If you adopted the 2026-05-19 cycle but haven't yet run on Windows, you can ignore this entry. If you have run on Windows (or expect to), the cleanest path is to:

1. Re-copy `.claude/hooks/post-tool-shift-left-audit.sh` from utils (the path-normalization fix is one new line near the top; verify the comment block then take the file as-is).
2. Re-copy `scripts/adopt_doctrine.py` if you keep a local copy (the UTF-8 stdio fix is at the top of the imports block).
3. If you scaffolded `src/<pkg>/utils/logger.py` from the utils template, port the broader `except` clause: add `ZoneInfoNotFoundError` to the import and to the except tuple.
4. Append `tzdata; sys_platform == 'win32'` to your `pyproject.toml` base dependencies if not already present.

`heimdall-darkroom` applied all four locally on 2026-05-28 (before this upstream patch existed); see [`heimdall-darkroom` `docs/sessions/20260528_doctrine_adoption.md`](https://github.com/jhutchison0/heimdall-darkroom/blob/main/docs/sessions/20260528_doctrine_adoption.md) for the discovery context.

### The three fixes

| # | File | Symptom | Fix |
|---|---|---|---|
| 1 | `scripts/adopt_doctrine.py` | `UnicodeEncodeError` on first invocation: `'charmap' codec can't encode character '→' in position 61`. The helper crashes before doing any work. | Reconfigure `sys.stdout` / `sys.stderr` to UTF-8 at module-load time. Fail-soft (wrapped in `try/except` for streams that don't support reconfigure). |
| 2 | `.claude/hooks/post-tool-shift-left-audit.sh` | Hook fires (exit 0) but does nothing — `case "$file_path" in */src/<pkg>/*.py)` cannot match `C:\…\src\<pkg>\foo.py`. Silent no-op for every Edit/Write on Windows. | Normalize backslashes: `file_path=${file_path//\\//}` after the jq parse. Also clarify in the trailing comment that `*` in case patterns matches across slashes, so subdirectories are covered. |
| 3 | `src/myproject/utils/logger.py` + `pyproject.toml` | On Windows + Python 3.9+ without `tzdata`, `ZoneInfo("America/Chicago")` raises `ZoneInfoNotFoundError` (a `KeyError` subclass — NOT `ImportError`/`ValueError`). The existing except clause didn't catch it; every caller of `get_logger()` crashed at import time. | Import `ZoneInfoNotFoundError` and add it to the `except` tuple. Also add `tzdata; sys_platform == 'win32'` to `pyproject.toml` base deps so timezones actually work, with the fallback as a belt-and-braces guard. |

### Bonus: two pre-existing Windows test failures fixed

While running the utils test suite to validate the fixes, two pre-existing Windows-only test failures surfaced in `tests/unit/test_adopt_doctrine.py`:

| Test | Symptom | Fix |
|---|---|---|
| `TestPlanCopies::test_sources_rooted_at_upstream` | `assert str(src).startswith("/fake/upstream/")` fails because `Path("/fake/upstream") / "x"` produces `\fake\upstream\x` on Windows. | Use `Path(src).is_relative_to(upstream)` instead of string-prefix comparison. |
| `TestSubstituteHook::test_executable_bit_preserved` | NTFS has no POSIX `+x` bit; `chmod(0o755)` is a no-op. The assertion `dst.stat().st_mode & 0o111` is `0`. | Skip on `sys.platform == "win32"` with an explanatory reason. |

### Files changed

```
scripts/adopt_doctrine.py                              (UTF-8 stdio reconfigure block at top of imports)
.claude/hooks/post-tool-shift-left-audit.sh            (path normalization + clarifying comment)
src/myproject/utils/logger.py                          (import ZoneInfoNotFoundError + add to except)
pyproject.toml                                         (+ tzdata; sys_platform == 'win32')
tests/unit/test_logger.py                              (+ TestTimezoneFallback regression test)
tests/unit/test_adopt_doctrine.py                      (Path.is_relative_to + skipif on win32)
```

### Verification

- Full utils logger + adopt_doctrine test suites: **45 passed, 1 skipped** (the +x test, now correctly skipping on Windows).
- `adopt_doctrine.py --dry-run` from a Windows shell **without** `PYTHONUTF8=1`: succeeds and prints `→` correctly.
- Patched hook fed a Windows backslash `file_path`: matches `*/src/myproject/*.py` and exits cleanly. No-op behavior on out-of-scope paths preserved.

### Provenance

- Discovery: `heimdall-darkroom` 2026-05-28 doctrine-adoption session — see [`docs/sessions/20260528_doctrine_adoption.md`](https://github.com/jhutchison0/heimdall-darkroom/blob/main/docs/sessions/20260528_doctrine_adoption.md) §6.
- Fix and propagation: this entry, utils 2026-05-29.
- The `tzdata` + `ZoneInfoNotFoundError` portion has actually been a known issue in heimdall-darkroom since 2026-04-22 (Phase 1 pivot session) but was never propagated upstream until now. Carried in heimdall's task list as "port back to utils template" for over a month.

---

## 2026-05-19: Doctrine Artifact Buildout + Skills Framework v2 + TDD Enforcement Hook

This is the largest propagation cycle to date. It bundles work from three sessions:
the doctrine-artifact buildout (LANGUAGE.md, CONTEXT.md, ADR system, propagation protocol),
the Wave 2 refactor of three legacy single-file skills into Anthropic's December 2025 open-standard directory form,
and the Pass 4 enforcement-layer build — a deterministic PostToolUse hook that audits shift-left-testing discipline on every Write/Edit to production code.

The cycle also catches up on the **Python 3.11 minimum bump** that was committed 2026-04-21 but never propagated.

Read this entry in full before merging anything — adoption mode varies per artifact.

### Files added (utils)

```
LANGUAGE.md
CONTEXT.md
docs/propagation-protocol.md
docs/session-doc-format.md
docs/adr/ADR-FORMAT.md
docs/adr/.gitkeep
docs/adr/0001-directory-form-mandatory-for-new-skills.md
.claude/skills/maintaining-ubiquitous-language/SKILL.md
.claude/skills/maintaining-project-context/SKILL.md
.claude/skills/recording-architecture-decisions/SKILL.md
.claude/skills/shift-left-testing/                       (directory replaces former single-file)
  SKILL.md
  TIERS.md
  PATTERNS.md
  MOCKS.md
  FIXTURES.md
  VERTICAL-SLICING.md
  ENFORCEMENT.md
  CI.md
  ANTIPATTERNS.md
.claude/skills/configuration-management/                 (directory replaces former single-file)
  SKILL.md + 5 sidecars
.claude/skills/python-venv-management/                   (directory replaces former single-file)
  SKILL.md + 2 sidecars
.claude/hooks/post-tool-shift-left-audit.sh              (executable; A5 PostToolUse audit)
scripts/adopt_doctrine.py                                (optional downstream-side adoption helper; see §23)
tests/unit/test_adopt_doctrine.py                        (35 tests for the helper)
```

### Files changed (utils)

```
CLAUDE.md                                                (Shift-Left Testing principle strengthened to test-first vertical-slice; hook reference)
.claude/agents/python-prototyper.md                      (workflow inverted to test-first; stale pillars.md ref repointed)
.claude/skills/SKILLS_FRAMEWORK.md                       (v2 — Anthropic Dec 18 open standard; YAML frontmatter; directory form; progressive disclosure)
.claude/README.md                                        (skills tree refreshed)
.claude/commands/session-end.md                          (Step 5 slimmed to reference docs/session-doc-format.md)
.claude/settings.json                                    (PostToolUse hook block added)
.gitignore                                               (added docs/design/hold/ and .claude/audits/)
pyproject.toml                                           (Python 3.11 min — bumped 2026-04-21)
config/project.yaml                                      (python.min_version 3.11 — bumped 2026-04-21)
```

### Files deleted (utils)

```
.claude/skills/session-end.md                            (reference content demoted to docs/session-doc-format.md)
.claude/skills/shift-left-testing.md                     (replaced by directory form)
.claude/skills/configuration-management.md               (replaced by directory form)
.claude/skills/python-venv-management.md                 (replaced by directory form)
```

### Files renamed (utils)

```
.claude/settings.local.json → .claude/settings.json      (Anthropic convention; settings.local.json now per-user override only, gitignored)
```

---

### Adoption-Mode Table (master)

Each artifact in this propagation has one of four adoption modes. Downstream maintainers — **read this table before merging anything**.

| # | Artifact | Mode | Notes |
|---|---|---|---|
| 1 | `LANGUAGE.md` (repo root) | **CUSTOMIZE** | Copy as starter template, then rewrite per your project's domains. Our terms (decision-science, escalation ladder, governance) likely do not apply verbatim. |
| 2 | `.claude/skills/maintaining-ubiquitous-language/` | **TEMPLATE-COPY** | Skill mechanics are universal. |
| 3 | `CONTEXT.md` (repo root) | **CUSTOMIZE** | Copy as starter template, then rewrite per your project's identity, mission, and constraints. The structure stays; the content is yours. |
| 4 | `.claude/skills/maintaining-project-context/` | **TEMPLATE-COPY** | Skill mechanics are universal. |
| 5 | `docs/adr/ADR-FORMAT.md` + `.gitkeep` | **TEMPLATE-COPY** | Format spec is universal. |
| 6 | `.claude/skills/recording-architecture-decisions/` | **TEMPLATE-COPY** | Skill mechanics are universal. |
| 7 | `docs/adr/0001-directory-form-mandatory-for-new-skills.md` | **TEMPLATE-COPY-WITH-NOTE** | The decision applies downstream because you're adopting the same SKILLS_FRAMEWORK v2. Copy it as your own ADR-0001 (or as ADR-NNNN if you already have ADRs). Update Decision-maker(s) field to attribute the local adoption. |
| 8 | `.claude/skills/SKILLS_FRAMEWORK.md` v2 | **TEMPLATE-COPY** | Universal. The military/civilian vocab crosswalk section stays as-is; you choose which side to use locally. |
| 9 | `.claude/skills/shift-left-testing/` (entire directory) | **TEMPLATE-COPY** | Replaces any prior single-file `shift-left-testing.md`. Discipline universal; sidecar paths reference `src/myproject/` only inside the hook script (see #12). |
| 10 | `.claude/skills/configuration-management/` | **TEMPLATE-COPY** | Replaces any prior single-file `configuration-management.md`. |
| 11 | `.claude/skills/python-venv-management/` | **TEMPLATE-COPY** | Replaces any prior single-file `python-venv-management.md`. |
| 12 | `.claude/hooks/post-tool-shift-left-audit.sh` | **CUSTOMIZE** | Copy script, **substitute the package path glob** `*/src/myproject/*.py` to match your repo's package (e.g., `*/src/yourpkg/*.py`). Everything else is portable. Run `chmod +x` after copying. |
| 13 | `.claude/settings.json` `hooks.PostToolUse` block | **TEMPLATE-COPY** | Merge into your existing settings.json (do not replace; preserve your env/permissions). Uses `$CLAUDE_PROJECT_DIR` so the path is portable. |
| 14 | `.gitignore` lines: `.claude/audits/` and `docs/design/hold/` | **TEMPLATE-COPY** | Append to your existing `.gitignore`. |
| 15 | `docs/session-doc-format.md` | **TEMPLATE-COPY** | Universal session-doc format spec. |
| 16 | `.claude/skills/session-end.md` **deletion** | **CONDITIONAL** | Only if your repo currently has it. Move the reference content out first (we put it in `docs/session-doc-format.md`); then delete. |
| 17 | `.claude/commands/session-end.md` (slimmed) | **TEMPLATE-COPY** | Replaces your existing one; Step 5 now references `docs/session-doc-format.md` instead of duplicating the body. |
| 18 | `docs/propagation-protocol.md` | **SKIP-OR-CUSTOMIZE** | Only relevant to **propagation hubs** (currently `utils` only). Skip unless your repo also serves doctrine to other repos. |
| 19 | Python 3.11 min bump (`pyproject.toml`, `config/project.yaml`, CLAUDE.md) | **TEMPLATE-COPY** | This is the catch-up from 2026-04-21. Verify your CI/local env supports 3.11 before merging. |
| 20 | `.claude/agents/python-prototyper.md` (test-first workflow + pillars ref fix) | **CUSTOMIZE** | Workflow change is universal, but the agent file contains hard-coded `src/myproject/` references in the Project Layout and Scope sections. Substitute to your package name. If you've previously customized this agent locally, diff first — see §9. |
| 21 | `CLAUDE.md` Development Principles strengthening (test-first vertical-slice) | **CUSTOMIZE** | Copy the wording template; adapt path references to your repo's package layout. |
| 22 | `.claude/settings.local.json` → `.claude/settings.json` rename | **TEMPLATE-COPY** | Anthropic convention. Your existing settings.local.json (if any) becomes per-user-override-only, gitignored. |
| 23 | `scripts/adopt_doctrine.py` + tests | **TEMPLATE-COPY** | Optional adoption helper. Automates the mechanical parts of this bundle (verbatim copies, hook substitution, settings.json merge, .gitignore append). See §23 for the action and the explicit non-goals. |

---

### 1. LANGUAGE.md and the `maintaining-ubiquitous-language` skill

A glossary of project-specific terms lives at the repo root. One-line definitions, no synonyms. Companion to `CONTEXT.md` (narrative) and `config/project.yaml` (structured state).

**Pattern source**: Matt Pocock's `grill-with-docs` skill (`CONTEXT-FORMAT.md`). Adopted as a pattern, **not adopted verbatim** — Pocock's vocabulary disambiguates TypeScript-ecosystem overloads. Yours needs to disambiguate the terms your project actually uses.

**Skill**: `.claude/skills/maintaining-ubiquitous-language/` is invoked when a new term emerges, when a definition becomes stale, or when an agent uses two words for the same thing.

**Action required**:
1. Copy `.claude/skills/maintaining-ubiquitous-language/` verbatim into your repo.
2. Copy `LANGUAGE.md` as a **starter template**. Replace the example sections (Decision Science, Agent Framework, Escalation Ladder, Governance & Propagation, Workflow Artifacts, Vocabulary Crosswalk, Anti-Glossary) with your project's actual domains. Keep the meta-structure: bold term, one-line definition, `_Avoid:_` synonyms when ambiguity exists.
3. Add LANGUAGE.md to your CONTEXT.md reading order (see §2) once both exist.

---

### 2. CONTEXT.md and the `maintaining-project-context` skill

A one-page narrative of the project's identity, mission, current state, and key constraints. Uses terms defined in LANGUAGE.md. For machine-readable state, defers to `config/project.yaml`.

**Pattern source**: Pocock's `CONTEXT-FORMAT.md`. Same adoption stance as LANGUAGE.md — pattern only, content yours.

**Skill**: `.claude/skills/maintaining-project-context/` — invoked at the start of significant new work, when the project mission changes, or when an agent needs to orient quickly.

**Action required**:
1. Copy `.claude/skills/maintaining-project-context/` verbatim.
2. Copy `CONTEXT.md` as a **starter template**. Replace Identity/Mission/Current State/Constraints/Key Relationships/Reading Order with your project's. Preserve the "Distinguishing This File from Adjacent Artifacts" table at the bottom — it prevents content from drifting into the wrong file.
3. Wire CONTEXT.md into onboarding: it should be the first file agents and humans read. Update your README (or equivalent) to point at it.

---

### 3. ADR System

Architecture Decision Records live at `docs/adr/NNNN-slug.md`. The triple-filter gate is the central discipline: write an ADR **only when** the decision is (1) hard to reverse, (2) surprising without context, and (3) the result of a real trade-off between genuine alternatives. If any one filter fails, document it elsewhere (commit message, session doc, inline comment).

**Pattern source**: Pocock's `ADR-FORMAT.md`. The triple filter is adopted verbatim.

**Files**:
- `docs/adr/ADR-FORMAT.md` — the template and the gate.
- `docs/adr/.gitkeep` — preserves the empty directory.
- `docs/adr/0001-directory-form-mandatory-for-new-skills.md` — first ADR, exercises the format. Captures the same decision you adopt when you adopt SKILLS_FRAMEWORK v2 (§5), so propagating it gives downstream a worked example and a real anchoring decision.
- `.claude/skills/recording-architecture-decisions/SKILL.md` — invocation rules; refuses to write an ADR when any filter fails.

**Action required**:
1. `mkdir -p docs/adr` and copy `docs/adr/ADR-FORMAT.md`. (Once ADR-FORMAT.md is in the directory it preserves itself in git — no `.gitkeep` needed. Copy `.gitkeep` only if you intend to leave the directory empty for a while.)
2. Copy `.claude/skills/recording-architecture-decisions/` verbatim.
3. Copy `docs/adr/0001-directory-form-mandatory-for-new-skills.md` as your own ADR-0001 (or as ADR-NNNN if you already have ADRs). Edit the Decision-maker(s) field to attribute local adoption. The decision applies in your repo because you're adopting SKILLS_FRAMEWORK v2 — so this is genuinely your decision too.
4. Add `docs/adr/` to your CONTEXT.md reading order (between propagation-protocol.md and docs/sessions/).

---

### 4. Propagation Protocol (`docs/propagation-protocol.md`)

Formalizes the doctrine-propagation governance: what counts as doctrine, the 5-question evaluation gate, batching rules, the cycle anatomy, downstream discovery, append mode, and rollback.

**Adoption mode: SKIP-OR-CUSTOMIZE.** This file is relevant only to repos that serve doctrine to other repos. Currently only `utils` does this. Most downstream repos can ignore it.

If your repo is also a hub (you propagate doctrine to other repos), copy `docs/propagation-protocol.md` and customize the "Discoverable Roster" section to match your downstream set.

---

### 5. SKILLS_FRAMEWORK v2 + Directory-Form Mandate

`.claude/skills/SKILLS_FRAMEWORK.md` is rewritten to v2. The substantive changes:

- **YAML frontmatter spec** — every SKILL.md starts with `name`, `description`, `version` (and optional `allowed-tools`, `model`, `memory`). Aligns with Anthropic's Dec 2025 open standard.
- **Directory form is now the default and mandatory for all new skills** — see ADR-0001. A skill is a directory containing `SKILL.md` and optional sidecar files. Single-file form is retained only for skills already migrated.
- **Progressive disclosure rule** — SKILL.md is the entry point and stays small (target <150 lines). Topical content moves into sidecar files (`PATTERNS.md`, `MOCKS.md`, etc.) loaded on demand. This protects the context budget when many skills exist.
- **Military/civilian vocabulary crosswalk** — for content that crosses to external audiences, substitute the civilian terms (PCC → pre-commit-check, OPORD → operations-order, etc.). Internal files keep military terms. Crosswalk lives in LANGUAGE.md.

Three legacy single-file skills were refactored to directory form in this cycle:

| Skill | Before | After | Sidecars |
|---|---|---|---|
| `shift-left-testing` | 1242 lines, single file | 9 files total: SKILL.md (103 lines) + 8 sidecars | TIERS, PATTERNS, MOCKS, FIXTURES, **VERTICAL-SLICING**, **ENFORCEMENT**, CI, ANTIPATTERNS |
| `configuration-management` | 1533 lines, single file | 6 files total: SKILL.md (88 lines) + 5 sidecars | STRUCTURE-AND-FILES, LOADER, SECRETS, VALIDATION, TESTING-AND-PATTERNS |
| `python-venv-management` | 623 lines, single file | 3 files total: SKILL.md (105 lines) + 2 sidecars | SETUP, TROUBLESHOOTING |

**Action required**:
1. Copy `.claude/skills/SKILLS_FRAMEWORK.md` verbatim — this is the spec for everything else in this section.
2. For each of the three legacy skills above, if your repo has the single-file version: **diff your local file against `utils` first** to surface customizations:
   ```bash
   diff .claude/skills/<name>.md <utils-path>/.claude/skills/<name>/SKILL.md
   diff .claude/skills/<name>.md <utils-path>/.claude/skills/<name>/PATTERNS.md     # repeat per sidecar
   ```
   If you find local-only content (project-specific examples, repo-customized commands, embedded fixture paths), copy it into the appropriate sidecar of the new directory form before deleting your single-file. Then: delete the old `.claude/skills/<name>.md`; copy the entire `.claude/skills/<name>/` directory in its place.
3. Copy ADR-0001 (§3) as your local record of the mandatory-directory-form decision.

---

### 6. Shift-Left-Testing Discipline: Vertical Slicing (`VERTICAL-SLICING.md`)

A new sidecar in the shift-left-testing skill encodes the **tracer-bullet TDD** discipline: write a failing test, then the minimum implementation that passes it, then move to the next slice. Adapted from Pocock's `tdd` skill; the rules are quoted verbatim where attributed.

The failure mode this prevents is the "horizontal slice" — writing all tests first, then all implementation — which looks productive but produces brittle code shaped by what the author *thought* the tests would need, not by what each test actually required.

**Rules** (verbatim from Pocock):
- One test at a time. Only enough code to pass the current test.
- Don't anticipate future tests.
- Never refactor while RED. Get to GREEN first. Refactor only when all tests pass.

**Action required**:
1. Already included if you adopt the new `.claude/skills/shift-left-testing/` directory (§5 step 2).
2. Surface the discipline in agent instructions — the `python-prototyper` agent update (§9) does this; mirror similar changes in any other code-writing agents you have.

---

### 7. Shift-Left-Testing Enforcement Layer (`ENFORCEMENT.md` + PostToolUse Hook)

**This is the most novel artifact in the cycle.** The skill alone is *probabilistic* — an agent may or may not invoke it on any given turn. The enforcement layer adds *deterministic* mechanisms so the discipline survives contact with agents that don't read the skill.

The enforcement gradient (documented in `.claude/skills/shift-left-testing/ENFORCEMENT.md`):

| Layer | Determinism | Blocking? | Mechanism |
|---|---|---|---|
| 1. The skill itself | Probabilistic | No | Agent reads when relevant |
| 2. CLAUDE.md Development Principle | Probabilistic | No | Agent reads at session start |
| 3. `python-prototyper.md` workflow | Probabilistic | No | Agent definition prescribes order |
| 4. **PostToolUse audit hook** | **Deterministic** | **No (logs + warns)** | Harness runs after every Write/Edit |
| 5. Stop hook diff audit | Deterministic | No | Not configured (next iteration) |
| 6. PreToolUse block hook | Deterministic | Yes | **Intentionally not configured** — see ENFORCEMENT.md |

Layers 1–4 are what this propagation ships. Layer 6 (hard-block) was MAUT-evaluated and rejected because false-positive risk on legitimate refactors / config edits outweighs the determinism gain. See `docs/reviews/20260519_pass4_enforcement_maut.md` if you want the analysis.

**What the hook does** (`.claude/hooks/post-tool-shift-left-audit.sh`):
- Fires after every `Write` or `Edit`.
- Exits silently for tools that aren't Write/Edit, paths outside `src/myproject/**/*.py`, and `__init__.py` / `conftest.py` / `test_*.py`.
- For everything else: looks for a `tests/**/test_<basename>.py` partner via `find`.
- If no partner: appends `MISSING_TEST` to `.claude/audits/shift-left-violations.log` and emits a one-line stderr warning the agent sees.
- If partner: appends `OK_TEST_EXISTS` log line.
- **Never blocks**. `set -uo pipefail` (not `-e`); always exits 0.

**Action required**:
1. Create `.claude/hooks/` directory in your repo.
2. Copy `.claude/hooks/post-tool-shift-left-audit.sh`.
3. **Substitute the path glob** — find this block in the script:
   ```bash
   case "$file_path" in
       */src/myproject/*.py) ;;
       *) exit 0 ;;
   esac
   ```
   Replace `myproject` with your repo's package name. **Bash `case` syntax notes**:
   - Single package: `*/src/yourpkg/*.py)`
   - Wildcard (any package under `src/`): `*/src/*/*.py)`
   - Multi-package alternation: list the full patterns joined by `|` — **not** parentheses. Correct: `*/src/pkg1/*.py|*/src/pkg2/*.py)`. **Wrong**: `*/src/(pkg1|pkg2)/*.py)` — that is regex/extglob syntax and is invalid in a plain bash `case` pattern. The script does not enable `extglob`, so the wrong form silently never matches and the hook does nothing (it still `exit 0`s, so you get no error — just empty audit logs).
4. `chmod +x .claude/hooks/post-tool-shift-left-audit.sh`
5. **Merge the hook block into your `.claude/settings.json`** — DO NOT REPLACE the whole file. Preserve your existing `env`, `permissions`, and any other top-level keys.

   **Case A — your settings.json has no `hooks` block**: add this as a new top-level key alongside `env` / `permissions`:
   ```json
   "hooks": {
     "PostToolUse": [
       {
         "matcher": "Write|Edit",
         "hooks": [
           {
             "type": "command",
             "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-shift-left-audit.sh",
             "timeout": 10
           }
         ]
       }
     ]
   }
   ```

   **Case B — your settings.json already has a `hooks` block** (e.g., you already configured a formatter or logger):

   - If your existing `hooks.PostToolUse` array does NOT include a `"matcher": "Write|Edit"` entry: append the entry object above (the inner object containing `matcher` and `hooks`) to the existing PostToolUse array.
   - If your existing `hooks.PostToolUse` ALREADY has a `"matcher": "Write|Edit"` entry: append the `{ "type": "command", "command": "$CLAUDE_PROJECT_DIR/...", "timeout": 10 }` object to that matcher's inner `hooks` array. Multiple commands run sequentially under the same matcher.
   - Validate after editing with `jq -e '.hooks.PostToolUse[] | select(.matcher == "Write|Edit") | .hooks[] | select(.command | endswith("post-tool-shift-left-audit.sh"))' .claude/settings.json` — exit 0 + prints your command = correct merge.
6. Add `.claude/audits/` to your `.gitignore` (the log file lives there).
7. Copy `.claude/skills/shift-left-testing/ENFORCEMENT.md` (included if you copy the whole directory in §5).
8. **Verify the hook is installed and fires**:
   ```bash
   # (a) jq is required by the hook script — verify it's available:
   command -v jq || echo "INSTALL JQ: the hook script needs it to parse stdin"

   # (b) The script must be executable. Windows / git config core.fileMode=false can lose this:
   test -x .claude/hooks/post-tool-shift-left-audit.sh || chmod +x .claude/hooks/post-tool-shift-left-audit.sh

   # (c) Pipe-test the script directly (simulates what the harness will send):
   echo '{"tool_name":"Edit","tool_input":{"file_path":"'"$PWD"'/src/<yourpkg>/<some_existing_file>.py"}}' \
     | .claude/hooks/post-tool-shift-left-audit.sh; echo "exit=$?"
   # Expected: exit=0; if the test partner exists, no stderr; if not, a [shift-left-audit] warning.

   # (d) End-to-end: Edit a real file in src/<yourpkg>/ via Claude Code, then:
   tail -1 .claude/audits/shift-left-violations.log
   # Expected: a fresh entry timestamped within the last minute.
   ```
   If (d) shows no fresh entry but (c) worked, the settings watcher hasn't reloaded — open the `/hooks` menu in Claude Code to refresh, or restart the session.
9. **Per-developer override**: anyone who wants to disable the hook can override in `.claude/settings.local.json` (gitignored). The shipped `.claude/settings.json` is team-wide.

**What the hook does NOT catch** (be honest with your team):
- Temporal vertical-slicing violations (all tests first, then all impl — both have test partners).
- Empty test stubs that exist but contain no assertions.
- Tests in non-standard locations (the inference is strictly `tests/**/test_<basename>.py`).
- Commits made outside Claude Code.

The skill is for what hooks can't catch.

---

### 8. Session-End Skill/Command Deduplication

`.claude/commands/session-end.md` and `.claude/skills/session-end.md` previously duplicated each other. We **removed the skill** and **slimmed the command** to reference a new doc:

- `.claude/skills/session-end.md` — **deleted**. The reference content (knowledge-graph edge types, body template, diagram guidelines) moved out.
- `docs/session-doc-format.md` — **new**. Holds the reference content.
- `.claude/commands/session-end.md` — Step 5 now reads "see `docs/session-doc-format.md`" instead of duplicating the body.

Rationale: session-end is user-invoked (it has side effects — commits files). Skills with side effects that auto-trigger are wrong by construction. Per Anthropic's own docs, command and skill with the same name are equivalent — keeping both is redundant.

**Action required**:
1. Copy `docs/session-doc-format.md` verbatim.
2. **Before deleting `.claude/skills/session-end.md`**, diff it against ours to surface any local customizations:
   ```bash
   diff .claude/skills/session-end.md <utils-path>/.claude/skills/session-end.md  # before utils deleted it; compare against the prior tagged commit if needed: git -C <utils-path> show cf946b5:.claude/skills/session-end.md
   ```
   If your file has local-only content (e.g., custom edge types, repo-specific body templates, embedded checklists), copy that content into `docs/session-doc-format.md` first. Only delete the skill file once nothing of value is lost.
3. Replace `.claude/commands/session-end.md` with the slimmed version that references `docs/session-doc-format.md`. If your command had local customizations, merge them in rather than overwriting.

---

### 9. `python-prototyper` Agent Workflow Inverted to Test-First

Previous workflow:
```
3. Implement the code
4. Write tests alongside the code in tests/
```

This was code-first-tests-second; the agent definition itself was actively undermining shift-left at the enforcement surface. Now:

```
3. Plan the vertical slices (list behaviors to test in priority order)
4. For each slice, in order:
   a. Write the next failing test in tests/ — confirm RED
   b. Write minimum code in src/ that passes it — confirm GREEN
   c. Do not refactor while RED; refactor only when all tests pass
5. Run full pytest
```

Also fixed: stale reference to `docs/design/pillars.md` (which doesn't exist in `utils`); now points to `CONTEXT.md` + `config/project.yaml`.

**Adoption mode: CUSTOMIZE** (master table row 20). The file contains hard-coded `src/myproject/` references in the **Project Layout** and **Scope** sections — substitute to your package name. There is also a reference to the audit-hook log path in the Design Principles section that mentions `src/myproject/`.

**Action required**:
1. **If you have not customized this agent locally**: copy `.claude/agents/python-prototyper.md` from `utils`, then find/replace every occurrence of `myproject` with your package name. Three sections contain it: Project Layout, Scope, and the Shift-Left Testing design principle.
2. **If you have customized this agent locally**: diff first.
   ```bash
   diff .claude/agents/python-prototyper.md <utils-path>/.claude/agents/python-prototyper.md
   ```
   Merge in: (a) the workflow inversion (steps 3–5 are now test-first vertical-slice), (b) the pillars-ref fix (CONTEXT.md + config/project.yaml instead of docs/design/pillars.md), (c) the strengthened Shift-Left Testing design principle (including the hook reference). Preserve your local customizations.
3. Verify after merging: the workflow section MUST list "write failing test" before "write minimum code." If any of your local edits restore code-first ordering, the agent will undermine the rest of this propagation.

---

### 10. CLAUDE.md — Test-First Development Principle

The Shift-Left Testing principle in CLAUDE.md is strengthened from "write tests alongside code" to a mandate for test-first vertical-slice with explicit reference to the hook.

**Action required**:
1. Update your CLAUDE.md Development Principles section. Wording template:

```markdown
### Shift-Left Testing (test-first, vertical-slice)
Every new behavior in `src/<yourpkg>/` is driven by a **failing test written first**, followed by the **minimum implementation** that makes it pass, then the next slice. This is vertical-slice (tracer-bullet) TDD; see [`.claude/skills/shift-left-testing/VERTICAL-SLICING.md`](.claude/skills/shift-left-testing/VERTICAL-SLICING.md).

Do not write a horizontal slice (all tests first, then all impl). Do not write production code without a failing test driving it.

A `PostToolUse` audit hook (`.claude/hooks/post-tool-shift-left-audit.sh`) fires after every `Write`/`Edit` to `src/<yourpkg>/**/*.py` and logs evidence to `.claude/audits/shift-left-violations.log`. The hook does not block; it produces an audit trail. See [`.claude/skills/shift-left-testing/ENFORCEMENT.md`](.claude/skills/shift-left-testing/ENFORCEMENT.md) for the full enforcement gradient.
```

Substitute `<yourpkg>` to match your package name.

---

### 11. Python 3.11 Minimum (catch-up from 2026-04-21)

Bumped from 3.10 in `utils` on 2026-04-21 but the propagation cycle that day was scoped to the docs/reviews convention and didn't carry this. Catching up now.

**Files affected**:
- `pyproject.toml` — `requires-python = ">=3.11"` (utils' pyproject does not declare a classifiers table; if yours does, update the `Programming Language :: Python :: 3.X` entries to remove 3.10 and add 3.11+)
- `config/project.yaml` — `python.min_version: "3.11"`, `python_requires: ">=3.11"`
- `CLAUDE.md` — "Language: Python (3.11+)"

Rationale: `zoneinfo` is in stdlib at 3.9+, `match` is 3.10+, but 3.11 brings tomllib (stdlib TOML parsing), Exception Groups, faster startup. Most CI images and local environments are at 3.11+ already.

**Action required**:
1. Verify your local environment and CI use Python 3.11+. `python --version`.
2. If yes: update your `pyproject.toml`, `config/project.yaml`, and CLAUDE.md to declare 3.11 minimum.
3. If no: defer this part of the propagation until your environment is upgraded. The other artifacts in this cycle do not depend on Python 3.11.

---

### 12. `.gitignore` Additions

```
# Scratch / hold area (per-repo thinking workspace)
docs/design/hold/

# Claude Code
.claude/audits/
```

`docs/design/hold/` is a per-repo workspace for strategic memos, attached docs, and scratch — tracked locally on the filesystem, gitignored. `.claude/audits/` is where the shift-left audit log lives.

**Action required**: append both to your `.gitignore` (after the existing `.claude/agent-memory/` and `.claude/settings.local.json` lines if you have them).

---

### 13. `settings.local.json` → `settings.json` Rename

Anthropic's convention: `.claude/settings.json` is the team-wide checked-in file, `.claude/settings.local.json` is the per-user override (gitignored). The previous filename used `settings.local.json` for team-wide content — backwards.

**Action required**:
1. If your repo has `.claude/settings.local.json` with team-wide content: `git mv .claude/settings.local.json .claude/settings.json` so the rename is tracked. (Plain `mv` won't work cleanly if `.claude/settings.local.json` was previously gitignored — the rename needs to enter git's tracking; verify with `git status` afterward.)
2. Confirm `.claude/settings.local.json` is listed in `.gitignore` going forward. Anything in it is now per-developer-override and not committed.
3. The hook configuration from §7 lives in `.claude/settings.json` (team-wide, checked in). Per-developer disable goes in `.claude/settings.local.json` (gitignored).

---

### 23. Optional Adoption Helper (`scripts/adopt_doctrine.py`)

A downstream-side helper that applies the **mechanical** parts of this bundle for you: the 10 verbatim copies, the hook-script `myproject` → `<yourpkg>` substitution, the `.claude/settings.json` `PostToolUse` merge, and the `.gitignore` append. Everything that requires human judgment (LANGUAGE.md content, CONTEXT.md content, CLAUDE.md merge, ADR-0001 attribution, python-prototyper customization, Python 3.11 bump, hub-only propagation-protocol, legacy single-file skill deletions, `settings.local.json` rename) is **deliberately left for you** — the script prints a checklist of those items with section references back to this entry.

**Explicit non-goals**: the helper does not delete anything, does not edit `LANGUAGE.md` / `CONTEXT.md` / `CLAUDE.md` / `pyproject.toml`, does not rename `settings.local.json`, and does not overwrite existing target files (any pre-existing target is skipped with a "review by hand" status). The settings.json merge preserves all existing top-level keys and any existing `PostToolUse` matchers; it appends ours as an additional entry and is idempotent on re-run.

**Action required**:
1. Copy `scripts/adopt_doctrine.py` into your repo's `scripts/` directory. (You can also run it from a local utils clone without copying — `python ~/projects/github/utils/scripts/adopt_doctrine.py` from your repo root.)
2. Optionally copy `tests/unit/test_adopt_doctrine.py` if you want the test partner local; otherwise the upstream tests are authoritative.
3. From your repo root, dry-run first: `python scripts/adopt_doctrine.py --dry-run`. Review the printed plan and the "MANUAL ATTENTION REQUIRED" checklist.
4. Re-run without `--dry-run` to apply: `python scripts/adopt_doctrine.py`. You will be prompted `Apply changes? [y/N]` unless you pass `--yes`.
5. Apply the manual-attention items by hand using this doctrine entry as your reference.

**Flags**:
- `--upstream PATH` — local utils clone (default `~/projects/github/utils/`).
- `--package NAME` — your downstream package name (default: auto-detect from `src/<pkg>/` if exactly one subdirectory exists).
- `--dry-run` — print the plan, write nothing.
- `--yes` — skip the confirmation prompt.

**Operational safety**: dry-run is the default mental model — the explicit prompt before any write is non-negotiable in the interactive path. The helper is idempotent: re-running after a partial adoption skips already-applied items.

**The risk of using the helper vs. by-hand adoption**: the helper itself is a single point of failure — a bug in the script applies the bug to every repo that runs it. Mitigations: (a) 35 tests covering all 9 functions including settings-merge edge cases (empty / other-matcher / our-matcher-already-present); (b) skip-don't-overwrite semantics on every target; (c) the helper deliberately refuses CUSTOMIZE artifacts so the human still applies the judgment-heavy ones. If you are uncomfortable with the helper, the manual adoption path below remains fully supported.

---

### Suggested Adoption Order

**Fast path (helper-assisted, see §23)**: dry-run `scripts/adopt_doctrine.py` from your repo root, review the plan and the manual-attention checklist, re-run to apply the mechanical 13 artifacts in one step, then work through the printed checklist for the 10 judgment-required items by hand.

**Slow path (fully by hand)** — within one merge session per repo:

1. **First — the framework spec**: copy SKILLS_FRAMEWORK.md v2 (§5). Everything else makes sense against it.
2. **Refactor the three legacy skills to directory form**: shift-left-testing, configuration-management, python-venv-management (§5).
3. **Add the ADR system**: ADR-FORMAT.md, .gitkeep, the skill, ADR-0001 (§3).
4. **Add the doctrine artifacts**: LANGUAGE.md + skill (§1), CONTEXT.md + skill (§2). Customize the content as you go.
5. **Resolve session-end dedup**: docs/session-doc-format.md, delete the skill, slim the command (§8).
6. **Update python-prototyper agent**: test-first workflow + pillars ref fix (§9).
7. **Update CLAUDE.md** Development Principles (§10).
8. **Wire the enforcement layer**: copy the hook script with path substitution, merge the settings.json block, update .gitignore (§7, §12, §13).
9. **Verify**: run your test suite (should be unaffected); edit any src/ file and check `.claude/audits/shift-left-violations.log` for a fresh entry.
10. **Python 3.11 bump** (§11) — only if your environment supports it.

---

### Rollback

If anything in this cycle breaks your repo, each artifact reverts independently:

- The **PostToolUse hook** never blocks tool calls — at worst it produces noisy stderr. Disable by removing the `hooks` block from `.claude/settings.json` (or override in `.claude/settings.local.json` with `"hooks": {}`).
- The **hook script** at `.claude/hooks/post-tool-shift-left-audit.sh` is referenced only by `.claude/settings.json`. After the settings-block removal above, the script file is inert. Delete or leave it; either is fine.
- The **directory-form skill refactors** are functionally equivalent to the single-file versions — Claude Code's skill discovery picks up both forms. If a refactored skill misbehaves, revert by restoring the prior single-file from git history and removing the new directory.
- **LANGUAGE.md / CONTEXT.md** are docs only — no code consumes them. Delete the files if they're not useful yet; the skills will simply not find a glossary/context to maintain.
- **ADR system** is docs only. Delete `docs/adr/` and `.claude/skills/recording-architecture-decisions/` if not useful.
- **`.gitignore` additions** (`docs/design/hold/`, `.claude/audits/`) — remove the lines if you want either path tracked. The `.claude/audits/` line is load-bearing for the hook (without it, the audit log would be committed and noisy); only remove if you've also removed the hook.
- **`settings.local.json` → `settings.json` rename** — `git mv` back if needed. Confirm `.gitignore` matches the choice.
- **Python 3.11 bump** is in `pyproject.toml`, `config/project.yaml`, CLAUDE.md — revert these three files to restore 3.10 minimum.
- **`python-prototyper.md` workflow inversion** — `git revert` the agent file; the previous code-first workflow returns. The Pass 4 audit notes that the previous workflow was actively undermining shift-left, so revert only if you've decided not to adopt the enforcement layer at all.
- **CLAUDE.md test-first principle** — revert that section if you've decided not to adopt the enforcement layer.

---

### Source Material and Attribution

- **Matt Pocock's [`mattpocock/skills`](https://github.com/mattpocock/skills)** — pattern source for `LANGUAGE.md` (CONTEXT-FORMAT.md adapted), `CONTEXT.md` (CONTEXT-FORMAT.md adapted), `ADR-FORMAT.md` (triple filter adopted verbatim), and `VERTICAL-SLICING.md` (tracer-bullet rules adopted verbatim where attributed). **Patterns adopted, vocabulary not** — Pocock's vocab is TypeScript-ecosystem-specific.
- **Anthropic's December 2025 skills open standard** — directory form with YAML frontmatter, progressive disclosure.
- **Pass 4 reviews** — `docs/reviews/20260519_pass4_doctrine_audit.md` (code-reviewer), `docs/reviews/20260519_pass4_enforcement_maut.md` (decision-scientist), `docs/reviews/20260519_pass4_enforcement_grill.md` (proposer). Read these if you want to understand why the enforcement layer is soft-deterministic rather than hard-block.
- **utils sessions** — `docs/sessions/20260519_doctrine_artifact_buildout.md` documents the original build; the current session doc (the one in this propagation's commit) documents the Pass 4 + enforcement-layer additions.

---

## 2026-04-21: Agent Output Convention — docs/reviews/ and YYYYMMDD_<subject>.md

**Files changed**: `.claude/agents/decision-scientist.md`, `.claude/agents/code-reviewer.md`, `.claude/agents/proposer.md`, `.claude/agents/python-prototyper.md`, `.claude/README.md`, `.claude/teams/decision-science.md`, `.claude/teams/feature-development.md`, `CLAUDE.md`, `config/project.yaml`

**Files added**: `docs/reviews/` directory

### Change

Agents that write reports, audits, or analysis now share a single output convention:
- **Directory**: `docs/reviews/` (dedicated, not the `docs/` root)
- **Filename**: `YYYYMMDD_<subject>.md` (date first, sorts chronologically)
- **Author**: goes in the file header, not the filename

Previously, agents wrote to `docs/` with inconsistent filenames (e.g., `decision_audit_YYYYMMDD.md` — date buried, no subject, not sortable). The new convention matches the session doc pattern and makes it easy to find the most recent review across all agents.

Each agent definition now includes a standard report header template:

```markdown
# [Report title]

**Author**: [agent-name]
**Date**: YYYY-MM-DD
**Type**: [MAUT audit / Code review / Config review / ...]
```

### Scope changes per agent

| Agent | Write scope (before) | Write scope (after) |
|-------|---------------------|---------------------|
| `decision-scientist` | `docs/` | `docs/reviews/` |
| `code-reviewer` | `docs/` | `docs/reviews/` |
| `proposer` | `docs/` | `docs/plans/` (proposals), `docs/reviews/` (analysis) |
| `python-prototyper` | `docs/` | `docs/sessions/`, `docs/plans/` (explicitly, no `docs/reviews/`) |

The `.claude/README.md` scope matrix was updated to reflect explicit per-directory rows (`docs/sessions/`, `docs/plans/`, `docs/reviews/`) instead of a single `docs/` column.

`config/project.yaml` `paths:` section now includes `reviews: "docs/reviews/"`.

### Action Required

**For all repos with agent definitions** — update each agent that writes reports:

1. **`decision-scientist.md`** (if present): change output path to `docs/reviews/YYYYMMDD_<subject>.md`. Add the standard header template to the Output Format section.

2. **`code-reviewer.md`** (or equivalent auditor): change output path to `docs/reviews/YYYYMMDD_<subject>.md`. Add the standard header template.

3. **`proposer.md`** (if present): no change to proposal location (`docs/plans/` was already correct). Add `docs/reviews/YYYYMMDD_<subject>.md` as the output for investigation-only reports. Update Scope Write to enumerate `docs/plans/` and `docs/reviews/` explicitly instead of the broad `docs/` grant.

4. **`python-prototyper.md`** (if present): narrow `docs/` Write grant to `docs/sessions/`, `docs/plans/` explicitly — prototypers should not write to `docs/reviews/`.

5. **`.claude/README.md` scope matrix**: replace single `docs/` row with three rows: `docs/sessions/`, `docs/plans/`, `docs/reviews/`. Assign Write access only to the agents that own each directory.

6. **`config/project.yaml`**: add `reviews: "docs/reviews/"` under `paths:`.

7. **Create `docs/reviews/`**: `mkdir -p docs/reviews && touch docs/reviews/.gitkeep`

8. **Team templates** (`.claude/teams/*.md`): update any role description that says "write to `docs/`" to name the specific subdirectory.

9. **`CLAUDE.md` agent table**: if `decision-scientist` is listed, confirm it shows `docs/reviews/` as its output. If it is absent, add it.

---

## 2026-03-31: Session-Start — Add Git Sync

**Files changed**: `.claude/commands/session-start.md`

### Change

Added `git fetch && git pull` as the first command in Step 4 (Verify Health). Session-start now syncs with remote before running tests or checking status.

### Action Required

Update your `.claude/commands/session-start.md` Step 4 to include the fetch/pull before other health checks:

```bash
git fetch && git pull # Sync with remote before anything else
pytest                # Verify all tests pass
git status            # Check for uncommitted changes
git branch -v         # Current branch state
```

---

## 2026-03-26: Decision Science Module — Shared MAUT/MCDA Utility

**Files added**: `src/myproject/decision_science/` (4 modules), `.claude/agents/decision-scientist.md` (new), `.claude/teams/decision-science.md` (new)

### 1. Shared MAUT Scorer

A new `decision_science` subpackage provides the infrastructure that 6+ repos were building independently:

- **`value_functions.py`** — 7 pluggable value functions: `linear`, `exponential`, `logarithmic`, `logistic`, `step`, `gaussian`, `piecewise_linear`. All return `float` in `[0, 1]`.
- **`scorer.py`** — `MAUTScorer` class with additive aggregation `U = Σ w×u`. Includes:
  - `from_yaml()` — config-driven model loading (mandatory, not optional)
  - `from_weights()` — bridge to `weights.py` `generate_weights()` output
  - `score()` / `rank()` — with weight validation and value function output bounds checking
  - `explain()` on `DecisionResult` — structured dict for programmatic consumption
  - `dominance_check()` — weight-independent dominated alternative detection
- **`sensitivity.py`** — `one_at_a_time()`, `monte_carlo()` (Dirichlet sampling), `scenario_compare()`, `robustness_report()` (single confidence metric)
- **`visualization.py`** — `radar_chart()`, `tornado_plot()`, `rank_stability_heatmap()` (matplotlib optional)

### 2. Decision-Scientist Agent

New Level 1 agent that audits decision models for MAUT correctness:
- Validates weights sum to 1.0, no negatives, value functions output in [0,1]
- Flags missing sensitivity analysis, inappropriate value function shapes
- Audit-only scope: reads everything, writes only to `docs/`

### 3. Decision-Science Team

New 5-agent team template: proposer + decision-scientist + python-prototyper + test-runner + code-reviewer. Use for any MAUT/MCDA work.

### 4. YAML Config Schema

Decision models are defined in YAML:

```yaml
criteria:
  - name: effectiveness
    weight: 0.35
    value_fn: linear
    params: {low: 0, high: 100}
  - name: risk
    weight: 0.40
    value_fn: gaussian
    params: {center: 0, sigma: 50}
  - name: survival
    weight: 0.25
    value_fn: logistic
    params: {midpoint: 0.5, steepness: 8}
```

### Action Required

**If your repo does MAUT/MCDA scoring** (tactics-game, quest-engine, project-megan, agent-eval, paperboy, elephant-graveyard):
- Review the shared module — it can replace your local scorer implementation
- Your domain-specific criteria, value function parameters, and profiles stay in your repo
- The scoring infrastructure, sensitivity analysis, and visualization come from utils
- Migration is opt-in and additive — nothing breaks if you don't adopt

**If your repo does NOT do MAUT/MCDA**:
- No action required — ignore this update
- The module exists if you ever need weighted multi-criteria decision analysis

**Agent/team adoption** (all repos):
- Copy `.claude/agents/decision-scientist.md` if you do any form of weighted scoring
- Copy `.claude/teams/decision-science.md` for MAUT/MCDA workflow support
- Update `.claude/README.md` agent roster and scope matrix if you adopt either

---

## 2026-03-24: Planning Framework, Proposer Agent, and Doctrine Propagation

**Files changed**: `.claude/commands/task.md`, `.claude/commands/session-start.md`, `.claude/agents/proposer.md` (new), `.claude/README.md`, `.claude/teams/feature-development.md`, `CLAUDE.md`

### 1. TCS Universal + Wave Terminology

- **TCS is now the universal task detail standard** — every task within a CONOP or OPORD is written at TCS (Task, Condition, Standard) level. The document type escalates the frame; the task granularity stays consistent.
- **"Wave" terminology adopted for tactical execution** — agent teams deploy in *waves* within CONOPs and OPORDs. "Phase" is reserved for strategic roadmap milestones (`project.yaml` build_phases). A campaign-level OPORD may contain phases of waves, but this is deliberate and infrequent.
- **New section added**: "Terminology: Phases vs Waves" in the escalation ladder.

### 2. Proposer Agent

- **New `proposer` agent** — analyzes problems and proposes bold approaches before implementation. Reads the full codebase, writes proposals to `docs/`. Instructed not to write code — same access pattern as `code-reviewer`.
- **Feature-development team updated** — workflow is now: proposer explores and proposes → code-reviewer challenges → user decides → python-prototyper builds → test-runner verifies.
- **Agent roster is now 4 agents** — test-runner, code-reviewer, proposer, python-prototyper.
- Inspired by the AgenticSciML paper (arxiv.org/html/2511.07262v2) — structured debate before implementation produces better solutions than jumping straight to code.

### 3. Doctrine Propagation System

- **Upstream doctrine notifications** — utils now maintains this changelog and can propagate notifications to downstream repos via `.claude/upstream-update.md`.
- **Session-start check (Step 3.6)** — `/session-start` now checks for `.claude/upstream-update.md` and surfaces it if present. This is how you'll receive future updates.

### Action Required

**Planning framework**:
- Review your `.claude/commands/task.md` escalation ladder against `utils/.claude/commands/task.md`
- Update "phase" references within CONOP/OPORD descriptions to "wave"
- Add TCS detail requirement to CONOP and OPORD level descriptions
- Add the "Terminology: Phases vs Waves" section
- Update your `CLAUDE.md` planning escalation summary to match

**Proposer agent**:
- Copy `.claude/agents/proposer.md` from utils (or create your own adapted version)
- Add proposer to your agent catalog and scope matrix in `.claude/README.md`
- Update `.claude/teams/feature-development.md` to include the propose → challenge → implement workflow
- Add proposer to your `CLAUDE.md` agent table
- Update any "3-agent" references to "4-agent"

**Doctrine propagation** (do this first so you receive future updates):
- Add Step 3.6 to your `.claude/commands/session-start.md`:

```markdown
## Step 3.6: Check Upstream Doctrine Updates

Check if `.claude/upstream-update.md` exists. If it does:
- Read and surface the contents to the user
- Flag it prominently: **"Upstream doctrine update available — review before proceeding"**
- Do NOT delete the file — the user decides when to act on it
```

- After reviewing all updates, delete `.claude/upstream-update.md` from your repo
