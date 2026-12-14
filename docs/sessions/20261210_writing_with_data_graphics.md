# Session: Writing with Data Graphics

**Date**: 2026-12-10 (Nidhogg)
**Branch**: topic/sparkline-example, merged to main on the user's word
**Tags**: #session #doctrine #figures #notebooks

**Documents**: [SKILL.md](../../.claude/skills/writing-with-data-graphics/SKILL.md), [SPARKLINES.md](../../.claude/skills/writing-with-data-graphics/SPARKLINES.md), [DISPLAYS.md](../../.claude/skills/writing-tours-and-case-notebooks/DISPLAYS.md)
**References**: [tasks.md](../tasks.md); [gaps.md](../gaps.md), rows G19, G20 and G21
**Follows**: [20261123_display_work_lands_on_main.md](20261123_display_work_lands_on_main.md)
**Cites**: Edward Tufte, "Sparkline theory and practice" and two entries of his notebooks page (edwardtufte.com); *Beautiful Evidence*, pp. 46 to 63

---

## Summary

The user asked for a skill given to sparklines and named it with Tufte's phrase, "writing with data graphics" (*Beautiful Evidence*, p. 49). This session wrote the skill as a draft, rewrote it twice on the user's corrections, built a worked example of it test-first, and set four word-sized graphics into the hub's two notebooks. The user looked at the examples in VS Code in dark mode, said they look great beside Tufte's own, asked for a small tune for a dark page, and then asked for the merge.

## Key Decisions

| Decision | By | Rationale |
|---|---|---|
| The skill is named `writing-with-data-graphics` | the user | Tufte's exact phrase, and it fits the house naming |
| The skill stands alone: it starts once the data, the sentence and its point exist, and any caller may reach it | the user | A notebook, a report or a status line each builds its own context first. The lead had asked which skill depends on which; the user's answer was that no chain is needed |
| A rulebook is the wrong form: one idea, a grammar and moves taken from Tufte's examples | the user, after two examples of Tufte's failed or strained the lead's eight rules | "We are getting too far into rules and guidelines"; the boxed close-up is "the spirit of the sparkline" |
| The ruling of 2026-11-23 stands, and the hub also holds a worked example | the user | The hub describes the kit and each repo builds its own; an example says "you do not have to, and here is one way". Adoption is optional and improvement is encouraged, with results reported back |
| A sentence that holds a graphic is shown once, not printed again as text | the user | Printing the plain form beside the rendered one goes against the aim |
| A notebook types no colour | the user | The one hex value in each notebook had to go. The lead put two named accents in the module; that home is the lead's choice, and config is the alternative if the user wants it |
| One tune for a dark page, and no options: a larger point, a slightly stronger band, an accent that reads on white and on dark | the user asked and deferred the choice; the lead chose | The print red measured a contrast of 2.26 on VS Code's dark background. The band stays grey: the user offered amber, and the lead kept grey because a hue there is a third colour and would be louder than the one mark the sentence is about |
| Merge `topic/sparkline-example` to `main` | the user, by asking for the merge after the lead had named the gate | The user's look has happened. The `code-reviewer` pass has not; it is waived for the merge and stays a task |
| The order of work from here: expand the existing figures, then sparklines in the descriptions, then a notebook on sparklines alone | the user | Reps before the teaching notebook, which will show what to do and what not to do |

## Work Completed

**The skill, 0.1.0, a draft kept out of propagation.** Two files. `SKILL.md` holds the idea (Tufte's sentence, "Placed in the relevant context, a single number gains meaning"), a grammar of noun, number and sparkline, eleven moves, three biases the moves correct (recency, streaks, false precision), three questions to ask of a result, and the house limits kept apart from Tufte's advice. `SPARKLINES.md` walks his examples in his order, gives his construction notes, describes the worked example, and says how each source was read.

Three versions were written. The first was eight kernel rules. The user tested it against Tufte's exchange-rate table: it failed one rule and strained two, and three rules were reworded. The user then supplied the page as a PDF, and the lead rebuilt the skill around Tufte's idea in place of rules. Reading the page whole showed three places where the rules had misread him: his "mix of 2 colors" is about four-colour printing and not a cap on hues, he allows modest importance flags, and he calls block characters better than nothing where they carry their first and last numbers.

**Sources.** The user printed two of Tufte's pages to PDF under `docs/design/hold/`, which git ignores. The lead read the text of both in full and looked at the figures as rendered images. The second page added the short stack, an estimate with its bounds set small beside it, and Tufte's own history of sparklines. Seeing the figures added the pile (nine funds overlapped, one in colour) and the detail that the boxed close-up keeps its ties.

**The worked example.** `src/myproject/utils/sparklines.py`, standard library only, five functions (`sparkline`, `tied`, `short_stack`, `prose`, `table`) and two named colours. Built one move per slice with `tests/unit/test_sparklines.py`, 36 tests that parse the markup and read the geometry back; the module's lines and branches are all exercised. Not built: the pile, the close-up in its place, real among random, binary rows.

**The notebooks.** Four uses, each with asserts beside it:

| Notebook | Use |
|---|---|
| Tour, section 2 | The four value functions as a stack on one utility scale |
| Cases, case 3 | The textbook formula against the package at 200 rates |
| Cases, Limit | A share of draws with its 95% bounds as a short stack |
| Cases, Confidence | River Bend's total across its flood record, in a sentence, with a band from third place's total to the leader's |

**After the first commits.** The dark-page tune changed three constants and two colours, each held by a test: the accents' contrast on a white and a dark page, the mark's size, the band's strength. A test pass prompted by a hook then found the notebook display hook untested and three inputs with poor errors (a sentence naming a part not given, a value that is not finite, a table with no rows); each got a test first and a clear refusal.

**The notebook skill, 0.4.1.** Two display rules changed on the user's word: show the sentence once, and type no colour.

**What the first uses taught.**

- An assert caught a wrong sentence. The lead wrote that drive time loses utility fastest over its first minutes; the curve says the opposite, and the assert failed until the sentence was corrected.
- One candidate was dropped: a stack of the leader's margin as each weight moved drew four nearly flat lines along a grey field. Two numbers per row already said it.
- One use is weak and was kept for a person to judge (gap G21).

## Pillar Compliance

| Pillar | State |
|---|---|
| Simplicity First | One module, five functions, no dependency. The first draft of the skill carried a table of helper signatures nobody had built; the worked example replaced it |
| Shift-Left Testing | Each slice had a failing test first. One edit to the module went through the shell, which the audit hook does not see, so the log lacks that edit |
| Config-Driven | Found and fixed by `/pci`: a tour cell hard-coded three raw ranges the model file already states, and now reads them from the model. The two accent colours live in the module as named constants, not in `config/`; that is a deviation if the user reads the pillar as covering drawing choices |

## Claims

| Claim | State | Evidence |
|---|---|---|
| The suite passes with the module, the changed notebooks and both skills | tested | `.venv/bin/pytest -q` printed `730 passed, 1 warning` on the branch's working tree, after the last edit and before the merge |
| Every line and branch of the module is exercised | tested | A coverage run over `tests/unit/test_sparklines.py` printed 97 statements, 0 missed, 28 branches, 0 partial. One unreachable branch was removed after that run, and the suite was run again |
| Every quotation in the new skill matches the text of one of the two PDFs, apart from named exceptions | tested | A script compared 67 quoted strings against the extracted text, case ignored, and printed 13 misses: three captions that sit inside figures and were read in the rendered images, the naming phrase from the book, one of the hub's own section names, and eight spans that are code or that the script paired wrongly. Run on the working tree after the last edit to the skill |
| Neither notebook types a colour | tested | A search of both files for a six-digit hex value and for `RED` printed 0 and 0 for each |
| The four uses render as markup in a browser | observed | Both notebooks' cells were run, the new cells' displays collected into one page, and the page rendered headless; the lead looked at the image. All 11 marks and 11 tied numbers carry the one accent |
| The four uses read well in a notebook front end | observed, in part | The user viewed the examples in VS Code in dark mode and said they look great. The user did not say which cells or whether both notebooks were run whole, and the dark-page tune made afterwards is unseen by a person (gap G21) |
| The tuned accents read on a dark page | observed | The new cells' displays were rendered on VS Code's dark background colour, `#1e1e1e`, and the lead looked at the image; the two accents measure 3.90 and 3.91 there and 4.28 and 4.26 on white |
| The moves that are not built can be built from their descriptions | UNVERIFIED: the pile, the close-up and real among random are described from Tufte's figures alone |
| Tufte's "single color, or by a judicious mix of 2 colors" supports the cap of two colours | retracted by the lead | Said to the user from an agent's reading of the page; the page read whole shows the sentence is about four-colour printing. Corrected in the skill and told to the user in the same turn the lead found it |
| No private term is in the commits this session made | tested | `/pcc` check 7 over the index with this doc staged; the count is in the session's last message, and the list is at the usual path on this machine |

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 0

## Next Steps

1. A `code-reviewer` pass over the module, its tests and the two skills. It was the branch's gate with the user's look, and it was waived for the merge. The user's next look at the notebooks, after the dark-page tune, closes gap G21.
2. The hub's existing figures against the display skill, the radar chart first. The user asked for this before more sparklines, and this session did not do it.
3. The pile, the close-up in its place, and an observed run among shuffled ones, test-first.
4. A notebook given to sparklines alone, with what to do and what not to do.
5. The user, with *Beautiful Evidence* open at pp. 46 to 63, gives each quoted sentence its page (gap G19 names the same need for three other citations).
6. Decide whether the accent colours move to `config/`, and whether `tests/unit/test_notebooks.py` gains a check for a typed colour, which would ship as a correction entry.
