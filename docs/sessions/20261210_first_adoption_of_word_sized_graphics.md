# Session: First Adoption of the Word-Sized Graphics

**Date**: 2026-12-10 (Nidhogg), second doc of the day
**Branch**: main in the hub; a topic branch in a sibling repo, fast-forwarded into that repo's local `main` on the user's word and deleted
**Tags**: #session #doctrine #figures #notebooks

**Documents**: [SKILL.md](../../.claude/skills/writing-with-data-graphics/SKILL.md), [SPARKLINES.md](../../.claude/skills/writing-with-data-graphics/SPARKLINES.md), [KIT.md](../../.claude/skills/writing-tours-and-case-notebooks/KIT.md)
**Modifies**: `src/myproject/utils/sparklines.py`, `tests/unit/test_sparklines.py`
**References**: [tasks.md](../tasks.md); [gaps.md](../gaps.md), rows G21 and G22
**Follows**: [20261210_writing_with_data_graphics.md](20261210_writing_with_data_graphics.md)
**Cites**: Edward Tufte, *Beautiful Evidence*, pp. 47, 49 and 50; John W. Tukey, "The Technical Tools of Statistics", *The American Statistician* 19 (1965), 23 to 28, at second hand

---

## Summary

After the merge the user gave four page numbers from *Beautiful Evidence*, confirmed the hub's notebooks after the dark-page tune, and asked what Tukey's 1965 paper adds. Then the user sent the skill to a sibling repo: review its notebooks and use the skill to explain hard ideas, show uncertainty and reduce bias. Agents set nineteen word-sized graphics into that repo's eight notebooks. The repo adopted the hub's worked example as its own module, and three improvements it needed came back to the hub.

## Key Decisions

| Decision | By | Rationale |
|---|---|---|
| Gap G21 closes | the user | "i've reviewed the notebooks, looks great", said after the dark-page tune |
| Tukey's paper enters the skill as a reference known at second hand | the lead | The paper is behind a paywall. Two later authors quote it; the skill says so and names them. Reading it stays a task |
| The sibling repo adopts the hub's module whole, as its own file, and its older kit sparkline is removed | the lead | One way to draw a sparkline per repo. The repo's copy and the hub's module have the same body as of this date |
| Three changes the sibling needed go back to the hub's example: `at=` for uneven spacing, `None` for a break in the line, a shortest width of four line-heights | the lead | The user's terms for the example: pick it up, improve it, report back |
| The sibling's work is committed on its local `main`, with no topic branch kept and nothing pushed | the user | "let's do local commits on that repo main, no special branch necessary" |

## Work Completed

### Pages and Tukey

- `SKILL.md` and `SPARKLINES.md` carry the user's pages: the naming phrase on p. 49, two sentences on p. 47, and "approximately right rather than exactly wrong" on p. 50.
- `SPARKLINES.md` gained "Behind Tufte: Tukey". The 1965 paper is cited by Tufte on p. 50; the hub has read two quotations from it in later authors and not the paper.
- `KIT.md` in the notebook skill now points to the hub's module for word-sized graphics; its older rows are gone.

### The module

- `sparkline` takes `at=` for values that are not evenly spaced, and `None` in the values breaks the line. A lone value between two breaks is drawn as a speck.
- The shortest default width went from two line-heights to four.
- Nine refusals are named `ValueError`s, each with a test.

### The sibling repo

- Eight notebooks gained nineteen word-sized graphics: sentences with a line and a tied number, short stacks for bounds, and small tables of lines on one scale.
- Its module and tests are the hub's, with its own imports. Its older kit sparkline and the sixteen tests that covered it were removed.
- The draft skill and the notebook skill at 0.4.1 were copied in.
- Three commits sit on its local `main`. Its topic branch and worktree are removed.

### What the adoption showed is still missing

A tie between two vertices, a row of discrete counts, a display in the middle of a cell, the pile, the close-up, real among random, and rows of yes-or-no values. `SPARKLINES.md`, "Reported back by the first repo to adopt it", holds the list.

## Claims

| Claim | State | Evidence |
|---|---|---|
| The hub's suite passes with the module's three changes | tested | `.venv/bin/pytest -q` on the working tree this doc was committed from; the count is in the session's last message |
| The sibling's suite passes on its local `main` at `8edf612` | tested | Its `.venv/bin/pytest -q` printed `569 passed in 10.23s` after the fast-forward |
| The sibling's lint and types are clean | tested | `ruff check .` printed `All checks passed!` and `mypy src` printed no issues in 27 source files, on the worktree before the commits; the commits changed no file after that run |
| The sibling's three commits are local only | observed | Its `git status -sb` printed `## main...origin/main [ahead 3]` after the fast-forward |
| The nineteen graphics render as markup in a browser | observed | Each notebook's cells were run, the displays collected into pages and rendered headless; the lead looked at the images |
| The nineteen graphics read well in a notebook front end | UNVERIFIED: nobody has opened any of the eight in a front end (gap G22) |
| The sibling's change has had a second reader | UNVERIFIED: none was run; that repo's rule asks for one before a merge, and the user chose local commits on `main` |
| The sibling's existing matplotlib figures were reviewed for clarity and message | not done | The user asked for it; the round added word-sized graphics and changed no figure |
| The sibling changed 15 files | retracted by the lead | Said before the skill files were synced; the measured count was 19, corrected in the next message |
| No private term is in the hub's commit | tested | `/pcc` check 7 over the index with this doc staged; the count is in the session's last message |

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 0

## Next Steps

1. In the sibling repo: a second reader, a person's look in a front end (G22), the review of its matplotlib figures, its own session doc, then a push.
2. In the hub, in the user's order: the existing figures against the display skill, the radar chart first; sparklines in the notebook descriptions; the pile, the close-up and real among random, test-first; then a notebook given to sparklines alone.
3. The `code-reviewer` pass over the skill, the module and its tests, still owed from the first merge.
4. Tukey's 1965 paper, read whole. A copy placed in `docs/design/hold/` is enough.
