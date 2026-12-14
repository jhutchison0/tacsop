---
name: writing-with-data-graphics
description: How to write with sparklines, Tufte's word-sized graphics, in a sentence, a table or a heading. One idea, a small grammar, and a set of moves taken from his own examples, each adding the context that gives a number its meaning. Use when a sentence or a table already states a value and what surrounds that value (its history, its normal range, its neighbours, chance, its bounds) would change how a reader takes it.
version: "0.1.0"
---

# Writing with Data Graphics

A sparkline is a graphic the size of a word, set where a word or a number could go. This skill says how to write with one, given that the context already exists: the data, the sentence, and the point the sentence makes.

The name is Tufte's phrase. The sparklines chapter of *Beautiful Evidence* says that the wordlike qualities of sparklines create "the wonderful possibility of *writing with data graphics*" (p. 49, on the maintainer's reading of the book, 2026-12-10).

Scope, stated once: this skill does not find the data, choose the claim, or write the sentence. A notebook, a report or a status line does that first, by its own rules. `designing-clear-data-displays` governs how the ink goes, and `writing-simple-and-direct` governs the sentence. This skill is about the join.

**Status**: 0.1.0, a draft kept out of propagation. It rests on Tufte's online draft of the chapter, read whole on 2026-12-10, and on two entries of his notebooks page. A first example was built from it the same day, with four uses in the hub's notebooks. No person has yet seen those in a notebook front end, and no reviewer has read the skill or the code.

## The Idea

> "Placed in the relevant context, a single number gains meaning." (*Beautiful Evidence*, p. 47)

Everything Tufte does in the chapter is that sentence applied again. A number is set beside its history. The history is set against what is normal. The last year is set inside the last five. One row is set among its neighbours. An observed run is set among runs that chance would make. Each move brings the context to where the reader's eye already is, at the size of a word, so the comparison costs nothing.

When a question comes up that nothing here answers, Tufte's own guide is to "make it wordlike and typographic", an idea that he says "leads to reasonable answers for most questions about sparkline arrangements". Ask what a careful typesetter would do with a word in that place.

## The Grammar

"The most common data display is a noun accompanied by a number" (p. 47): glucose 6.6. A sparkline is a third part that joins them, and it behaves as a word does.

- It can go "everywhere a word or number can be: embedded in a sentence, table, headline, map, spreadsheet, graphic".
- Several can describe one noun, "just as multiple columns of numbers report various measures of performance".
- Sparklines on a page are arranged as words are: in sentences, in columns, in paragraphs. No frame, no caption, no "Fig. 17-B".
- It is all data. "Sparklines have a data-ink or data-pixel ratio = 1.0, consisting entirely of data, with no non-data at all." No frame, no tick, no axis.
- Its scale comes from its neighbours: "sparklines are directly quantified by numbers on or near the sparkline itself".
- The numbers carry the exact values and the line carries the shape. "The idea is to be approximately right rather than exactly wrong." (p. 50, where Tufte credits John Tukey; see `SPARKLINES.md`, "Behind Tufte: Tukey")

## The Moves

Things a writer can do, each from an example of Tufte's. They are a vocabulary, not a checklist: use the ones the content calls for. `SPARKLINES.md` walks through each example.

| Move | The context it adds | Tufte's example |
|---|---|---|
| The line | A number's own history | Glucose, the last 80 readings |
| The tie | A quantity for the line: a marked point and its number in one colour | The red dot and the red 6.6 |
| The band | What is normal | The grey band of normal glucose |
| Low and high | The range, where no normal exists | The euro's yearly low and high, in blue |
| The stack | Related nouns, read in parallel | Glucose, respiration, temperature; ten mutual funds |
| The pile | Many like nouns on one baseline, the odd one in colour | Nine funds overlapped, the bond fund in red |
| The close-up in its place | The recent inside the long | Twelve months boxed within 65 |
| The column | History beside the values a reader decides from | The exchange-rate table; the fund table |
| Real among random | What chance alone would draw | A season's wins and losses above ten shuffled seasons |
| The short stack | An estimate's bounds, set small above and below it | −0.004 with +0.014 over −0.011, at a stated 68% level |
| The sentence | All of it, in running text | The line set mid-sentence, as a word |

## Against Bias

Some of the moves exist to correct a reader's judgment, which is why this skill matters for decision support.

- **Recency bias.** A table of current levels gives the newest value all the weight. Tufte: "the year-long daily history reduces *recency bias,* the persistent and widespread over-weighting of recent events in making decisions". The column is the remedy.
- **Streak bias.** People see clusters, streaks and momentum in random data. Tufte sets the observed sequence above ten random ones built from the same record. His verdict: "Hard to see the difference between real and random." He calls it an interocular trauma test, because the comparison hits the analyst between the eyes at the moment of inference.
- **The chosen window.** A short history is a choice, and so is the one figure shown of many drawn. Tufte, in his course, of a board deck with two quarters on it: "I'd like to see the last 50 quarters" (course video, 1:13). A sparkline costs a word's width, so the long record is nearly free; give the whole of it, or say what was left out and how many versions were tried.
- **False precision.** A bare estimate reads as exact. The short stack sets the bounds where the number is, so no reader meets one without the other. Tufte adds the caution that such bounds rest on assumptions "not completely accurate": "independence of observations, models of error, absence of cherry-picking, p-hacking".

## Three Questions

Ask these of the result, in place of a rulebook.

1. **Is it wordlike?** As tall as the type, in the text's ink, with no frame, sitting where a word could.
2. **Does every mark lead to a number?** Tufte, of a reader's sparkline: "The red dot should refer to a specific number". A coloured point with no number, or a line with no value anywhere near it, is a shape.
3. **"Do the prominent visual effects convey relevant content?"** If the first thing the eye meets is a frame, a flag colour or a pattern of white space, the design is louder than the data. His shorthand: max[data], min[design].

## House Limits

These are the hub's, not Tufte's.

- **Two colours at most** beyond the text's ink and grey, by the maintainer's ruling of 2026-11-23. Tufte's exchange-rate table uses two.
- **No typed colour.** A notebook or a report writes no hex value and no colour name. The accent comes by name from the module that draws, so every tie in a repo is one colour and changing it is one edit.
- **Show the sentence once.** A sentence written with a graphic is displayed rendered. Its plain form is for a test and for a medium that cannot draw, never a second copy beside the first.
- **Adoption is optional, and improvement is the aim.** The hub holds one worked example, `src/myproject/utils/sparklines.py`, with its tests and its uses in the hub's two notebooks. A repo may copy it, change it, or build a better one, and a repo that improves on it reports back what it changed.
- **Redraw, never copy.** Tufte's examples are rebuilt on a repo's own data. His sentences are quoted singly, with his name.
- **Where no graphic can render**, and only there, write the sentence with its first and last numbers.

## When to Use, and Who Calls

- A sentence, a table cell or a heading states a value, and what surrounds it would change how a reader takes it
- A table of current values goes to a reader who will decide from it
- A report claims a streak, a trend or a turning point
- A repo extends the word-sized helper in its display kit

Run the display skill's pre-question first: two numbers are a sentence, and a line through three points is decoration. Nothing requires this skill and no caller is special. A case notebook reaches it from its `DISPLAYS.md`; a report, a review or a status line reaches it the same way.

## Sidecar Files

- [SPARKLINES.md](SPARKLINES.md): Tufte's examples in his order and what a writer takes from each, his construction notes, what the moves ask of a kit's helper, where a sparkline renders, what is not settled, and how the source was read.

## References

- Edward R. Tufte, *Beautiful Evidence* (2006), "Sparklines: Intense, Simple, Word-Sized Graphics", pp. 46 to 63. The naming phrase is on p. 49.
- John W. Tukey, "The Technical Tools of Statistics", *The American Statistician* 19 (1965), 23 to 28, which Tufte cites on p. 50. Not read here; known at second hand.
- Edward Tufte, "Sparkline theory and practice", edwardtufte.com/notebook/sparkline-theory-and-practice-edward-tufte/ (posted 2004-05-27). His draft of the chapter and his comments through 2015.
- Edward Tufte, "Sparklines History by Tufte: 1324 to now" and "Displaying estimates +/- error, confidence bounds", two entries on edwardtufte.com/notebook/.
- The designing-clear-data-displays skill and the writing-simple-and-direct skill: the two this one joins.
- The writing-tours-and-case-notebooks skill, a draft: its `KIT.md` holds the recipe for `sparkline` and `prose`.
