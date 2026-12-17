# Session: Minard and the Six Principles

**Date**: 2026-12-16 (Nidhogg)
**Branch**: main
**Tags**: #session #doctrine #figures #docs #in-progress

**Documents**: [MINARD.md](../../.claude/skills/designing-clear-data-displays/MINARD.md), [RULES.md](../../.claude/skills/designing-clear-data-displays/RULES.md), [REVIEWING.md](../../.claude/skills/designing-clear-data-displays/REVIEWING.md)
**References**: [tasks.md](../tasks.md); [gaps.md](../gaps.md), row G24
**Follows**: [20261213_muninn_catches_up_and_a_blocked_connection.md](20261213_muninn_catches_up_and_a_blocked_connection.md)
**Cites**: Edward Tufte, *Beautiful Evidence* (2006), pp. 122 to 139, and his online course, 1:39 to 1:41 and 2:00 to 2:20; Charles Joseph Minard, "Carte figurative", 1869

---

## Summary

The display skill gained an essay, `MINARD.md`, that reads Minard's map of the 1812 campaign through Tufte's six principles and says what we do about each. The skill also stopped treating two of the six, causality and multivariate display, as optional. **All of it is a draft and a work in progress.** The user likes it on a first reading and will reread it on 2026-12-17. The plan is to keep improving our understanding of visualization and design, and these files will change as we do.

## Work Completed

### The question

The user asked whether the skill needs more on the six principles than one table row, since Tufte gives them some fifteen pages. The course transcript, kept in the gitignored hold directory on this box, answered it. Tufte ranks all six together. The skill had left principles 2 and 3 out of the kernel and cited them only where a display claims a cause or carries more than two variables. The 2026-12-10 review of the course had flagged this, and 1.2.1 did not act on it.

### The essay

`MINARD.md` is written for a person and not for an assistant. It credits the principles and the choice of map to Tufte, uses our own words with short quotations, and marks which observations are ours. It carries a public-domain scan of the map. Three things in it are ours:

- **A count of where the men were lost.** About two thirds of the loss (267,000 of 412,000) is drawn before the retreat, and the temperature chart covers none of it.
- **Minard's liberty with the data.** He drew two detached corps as if they had marched with the main army, and said so on the sheet.
- **Our radar chart, read through the same six.** Swapping two spokes moves one site from the second-largest shape to the smallest. The essay redraws the chart as a table.

### The rules (display skill 1.3.0)

- Causality and multivariate display now bind any display that supports a decision, each with a test.
- Rule 7's test also asks who made the figure, what was done to the data, and where the data are.
- `REVIEWING.md` passes 1 and 2 apply both. The eight kernel rules did not change, so no `CLAUDE.md` block changes.

## Key Decisions

| Decision | By | Rationale |
|---|---|---|
| A long essay as a sidecar, with the terms table pointing to it | the user proposed it, the lead placed it | It travels with the skill and loads only when opened, so its length costs little |
| The essay explains and `RULES.md` decides | the lead | Two places that state a rule drift apart |
| Commit as a draft, without waiting for the reread | the user | The user likes committing work in progress |

## What We Expect to Learn Next

The user asked whether every poor figure will turn out to break a rule here. Not always. The radar chart's worst fault matched no rule, and the skill says nothing about colour blindness. A figure that misleads and breaks no rule shows a gap in the guidance. Gap G24 sets a trial: the user lists what confuses them in each of the hub's three older figures before a review runs, and the two lists are compared.

## Claims

| Claim | State | Evidence |
|---|---|---|
| The hub suite passes with these changes | tested | `.venv/bin/pytest -q` printed `742 passed, 1 warning`, on the staged tree before this commit |
| The register accepts G24 | tested | `.venv/bin/pytest tests/unit/test_gaps.py -q` printed `31 passed`, after the row was added |
| Living docs name no missing file | tested | `/pcc` check 5, file pass and directory pass: 0 MISSING lines |
| No private term is in the index or in unpushed commits | tested | `/pcc` check 7: no line printed, with a list of 6 terms present, over the index; there were no unpushed commits |
| About two thirds of the loss precedes the retreat | tested | Arithmetic on the numbers read from the scan: (340,000 - 100,000 + 60,000 - 33,000) / 412,000 = 0.648. The lead first told the user "over three quarters", which counted two detached columns as dead, and corrected it the same day |
| Swapping storage and drive time takes River Bend from second-largest radar area to smallest | tested | Areas computed from `MAUTScorer` results on the tour fixtures: 0.0596 (second of four), then 0.0360 (last) |
| River Bend wins at 24 flood-free years | tested | Rescored with the one value changed: 0.781 against Airport Road's 0.763 |
| The essay agrees with the book and the course | observed | By the user, who has read all three, on a first reading. The wording has not been checked page by page |
| A second agent has reviewed the essay or the rule changes | UNVERIFIED: no review was run | The `code-reviewer` pass is in `tasks.md` |

The push follows this doc's commit and is reported in the session's last message.

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 0

## Next Steps

1. The user rereads `MINARD.md` on 2026-12-17 and gives a final word.
2. The radar chart, as the first trial for G24: the user's list first, then the review, then the redraw.
3. Add the two missing tests, for arbitrary order and for colour-blind readers, then a `code-reviewer` pass over 1.3.0.
4. Fold the first adopter's finding into the sparkline skill.
