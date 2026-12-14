# Review: Writing with Data Graphics 0.1.0, First Use Outside the Hub

**Author**: handbook session, AI CoP lane 01
**Date**: 2026-12-14
**Type**: Adopter's report (the skill asks a repo that improves on its worked example to report back what it changed)

## Verdict

The skill held up on first use outside the hub. Its moves were enough to write a case study's numbers as sentences. Rendering each figure and reading its plain-text form caught three faults before anyone else saw them; sections 2 and 3 list them. One rule needs a sentence more: the plain-text stand-in "with its first and last numbers" can repeat the sentence it sits in, and on a curve that rises and falls it drops the peak.

## 1. What Was Read and Built

| Material | State |
|---|---|
| `.claude/skills/writing-with-data-graphics/` | hub `db50422`, 0.1.0; copied verbatim into handbook at `8b566a5` |
| The kit: `scripts/kg_figures.py` in lane 01 (`01-knowledge-graphs`, an internal repo) | `270a0fe`: `spark`, `bar`, `sentence`, `count_column`, `dot_map`, and notebook 03's `relation_tail`, `documents_column` |
| Its tests | `tests/test_word_marks.py` and `tests/test_nb03_figures.py`, 20 tests, each written failing first |
| Its uses | `notebooks/case_study_broad_street.ipynb` (John Snow's 1854 cholera records: sections 1, 5, 6, 7, 8) and `notebooks/03_emit_memory.ipynb` (p1, p2) |

The lane did not copy the hub's `src/myproject/utils/sparklines.py`. It built its own marks on the lane's existing figure module, as the skill allows.

## 2. What the Lane Changed

1. **HTML and SVG strings, not matplotlib.** Lane participants install nothing new for a figure; notebook 01's figures set that rule on 2026-11-23. A mark is a `Mark(svg, text)`: the drawing for a notebook, the words for a reader without one.
2. **Two lines on one scale.** `spark(..., top=N)` sets the count a full-height bar stands for. The case study stacks fatal attacks and deaths per day on one scale, 143 at full height, so the lag between them reads as a shift and not as two shapes.
3. **The tie in ink.** The lane reserves red for "a finding: do not trust this yet", so a red dot cannot mark a date. `spark(..., dot=True)` puts an ink dot on the marked bar. Without it, 12 attacks beside a peak of 143 drew about one pixel tall at type height, and the mark could not be found.
4. **A zero draws nothing.** `bar(0, ...)` returns an empty mark. An empty bar still carried its margin and opened a gap before the full stop ("workmen ."), seen in a headless-Chromium render of the sentence.
5. **A figure that is not word-sized.** `dot_map` draws Snow's map: deaths as dots, one group in ink and drawn last so none is hidden, pumps as labelled squares, streets as gray hairlines, one scale for both axes. Labels needed a white halo to read over dense dots, and room on the right so an eastern label is not cut.

## 3. A Finding for the Skill

House Limits says: "Where no graphic can render, and only there, write the sentence with its first and last numbers." The lane's `spark` follows it: its words are `(first to last)`. Two problems came up on the epidemic curve:

- **It repeats the sentence.** A first draft read "From 19 Aug, fatal attacks (1 to 0) run from 1 to 0" in plain text. The sentence already gave both numbers.
- **It drops the shape's main fact.** For attacks that rose from 1 to 143 and fell to 0, the stand-in "(1 to 0)" hides the 143.

The lane rewrote its sentences to state the peak and the marked day, and kept the stand-in. A suggested sentence for the skill: *the words that stand in for a graphic carry what the sentence does not already say; for a line that turns, that is its first, its extreme, and its last.*

## 4. What Was Not Done

- No person has seen these marks in a notebook front end. They were checked in headless-Chromium renders, light theme only.
- No reviewer has read the kit or the case study.
- The hub's helper was not compared line by line with the lane's, so this note does not say which features the hub already has.
