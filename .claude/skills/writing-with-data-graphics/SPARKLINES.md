# Sparklines: Tufte's Examples and What a Writer Takes from Each

Sidecar of [SKILL.md](SKILL.md). Every quotation is Edward Tufte's, from "Sparkline theory and practice" (edwardtufte.com), his draft of the chapter in *Beautiful Evidence* and his later comments on the same page, or from the two notebook entries named where they are used. "Source" at the end says how it was read. Read his page for the figures; none is copied here.

## The Examples, in His Order

### Glucose: a number gains a history, a quantity and a standard

Tufte starts with the plainest display there is, a noun and a number, and adds one thing at a time.

| Step | What is on the line of type | What it adds |
|---|---|---|
| 1 | glucose 6.6 | Nothing yet |
| 2 | The path of the last 80 readings, then glucose 6.6 | History. But "this free-floating line is dequantified" |
| 3 | The newest point and the 6.6, both red | A quantity: the two "are tied together with a color accent" |
| 4 | A grey band behind the line | A standard: "the *normal range* of glucose, here as a gray band" |
| 5 | The same build for respiration and temperature, stacked | Neighbours: "fast effective parallel comparisons" |

**What a writer takes.** Build in this order and stop when the point is made. The order of the parts on the line is free: Tufte sets the line before the noun, and beside it the same thing with the line between the noun and its number. The band is quiet on purpose. Tufte's note on the stack says that high and low values show by peeking past the band, and not by flashing lights: "When everything is flashing, nothing is flashing." He later let the band's idea widen to flags for an interesting stretch, kept "modest, just strong enough to send the editorial or interpretative signal", with the line still plain to see through them, and never "vulgar stoplight charts".

### The exchange rate: where no normal exists, mark the low and the high

One row of a table: the dollar price of a euro, every day for a year. The oldest and newest rates are printed at the line's two ends and the year's low and high after it. "Colors help link the sparkline with the numbers": red for oldest and newest, blue for low and high, on the line and in the numbers alike.

**What a writer takes.** An exchange rate has no normal range, so there is no band. Four tied points do the band's work. Which standard to use is the content's call, and Tufte says as much of scaling: daily data "can be standardized and scaled in all sorts of ways depending on the content", by the range, by percent change, off a baseline.

### Sixty-five months and twelve: the close-up in its place

The table then gives each currency two lines, 65 months and the latest 12. Below it, a sketch draws the long line with a small box round its last stretch and the short line in a larger box beneath, so a reader sees where the year sits in the five. A thin rule joins the small box to the large one. Each line is named on the line itself, "5+ years" and "1 year", and each keeps its own red end points and blue low and high, so the tie survives the change of scale. These sparklines "reveal the details of the most recent 12 months in the context of a 65-month daily sequence".

Tufte's later comment names the move: "For data analysis, contextual zooms are preferred." They "enforce the micro-macro comparisons" and avoid the "where-am-I-now effect" of a zoom that erases the wider view. He adds that the aspect ratio changes between the two lines, and that it "should be data-driven to some extent".

**What a writer takes.** This is the chapter's first sentence at a second scale: the year is a detail, and the five years are its context. Never replace the long view with the close-up; set both, and show where one lies in the other. In a table the two column heads do it. In a sentence, name both stretches. The boxed sketch is for the place where the relation itself is the point.

### The table: history beside what a reader decides from

Tufte counts what the exchange-rate table holds: "24 numbers accurate to 5 significant digits", and beside them lines that show "about 14,000 numbers readable from 1 to 2 significant digits". Then the reason: "Tables sometimes reinforce recency bias by showing only current levels or recent changes; sparklines improve the attention span of tables."

His second table is a decision table by his own account. Ten mutual funds, a list of nouns with numbers, from which the analyst must "make a decision (buy, sell, hold) about the noun based on the data". He adds each fund's daily path for the year. The data area grows by 21% and shows about 5,000 more numbers. In the redrawn table each line sits at the left of its row, before the fund's name. The finding is one no column of returns gave: nine of the ten funds move alike, day for day, and only the bond fund differs.

He then shows it in three small rows. The bond fund's line alone; the nine other lines laid over one another on one baseline, where they merge into a single thick path; and all ten together, the bond fund in red, leaving the path where the others keep to it. Call it the pile.

**What a writer takes.** A decision table is where this skill earns its place in decision support. Add the column, state its stretch once in the head, and look down it before reading across. The lines may show that ten options are two, and a pile says so in the space of one line: like things overlapped, the one that differs in the accent.

### Real among random: a check against streaks

At the head of the page Tufte takes on a second bias. People see clusters and streaks in random data, and sports, financial and political reports are full of "narrative overreach" about momentum and turning points. His remedy: "randomize on time over the same data, and compare random streaks with the observed data". The season's sequence of wins and losses sits above ten random seasons built from the same record and the same home and road effects. The eye cannot pick the real one out. The figure is a live widget on his page and is not in the print read here; this account is from his words.

**What a writer takes.** Before a sentence claims a streak or a turn, set the observed line among shuffled ones. If it does not stand out, the sentence does not get written. This is the notebook skill's lineup (`DISPLAYS.md`, "Displays not yet built") at the size of a word, and it belongs to the confidence section of a case notebook as much as to a report.

### The short stack: an estimate carries its bounds

From Tufte's notebook entry "Displaying estimates +/- error, confidence bounds". His example is a paragraph of an astronomy paper in which each estimate is followed by its upper bound set small above the line and its lower bound set small below it, where a superscript and a subscript would go: −0.004, then +0.014 over −0.011. His caption: "A research paper on galaxy clusters shows +/- confidence limits by means of equation short stacks:". The paragraph states the level once, 68%, and the bounds need not be equal: a later one reads +0.025 over −0.028.

**What a writer takes.** A short stack is a word-sized graphic made of type alone. It puts the doubt where the estimate is, so the two cannot be quoted apart, and it shows a lopsided interval as lopsided, which "±" cannot. Say once what the bounds are (a level, a range of draws, a standard error) and over what; the notebook skill's `CONFIDENCE.md` holds those rules. Tufte's own warning travels with every one: the bounds are "usually based on assumption not completely accurate". In markup it is a superscript and a subscript on one number; his note says it is "Easy to do in LaTex".

### In the sentence

The chapter's last example of placement is the plainest: the built sparkline in running text, where a word would be. Arrangement follows from that. "Just as sparklines are like words, so then distributions of sparklines on a page are like sentences and paragraphs."

**What a writer takes.** Write the sentence so that it is true and complete without the graphic, then set the graphic beside the number it explains. On layout, Tufte to a reader: "Avoid all data frames; the physical location of the numbers, words, and graphics enforces the implicit grid".

## His Construction Notes

Tufte ends the chapter with production. In brief, and in his terms:

- **Start large, then shrink.** From his history of sparklines: they came from three principles, "maximize data density, minimize or zero-out non-data, and the shrink principle". His students drew a graphic at full size and reduced it three to five times. The method: "start large, then shrink way down to fit into sentences".
- **Aspect ratio.** The same data change shape as the ratio changes. His advice is to "use the *maximum* reasonable vertical space available under the word-like constraint, then adjust the horizontal stretch of the time-scale to meet the lumpy criterion": lumpy, not spiky and not flat, after Cleveland's finding that slopes are judged best near 45 degrees. His own lines run from 5 to 1 to 300 to 1. For several lines read together, pick one ratio from all of them. He allows that the task or the data may suggest something better.
- **Optical clutter.** Closely spaced lines vibrate, worst when line and gap are equal in width and strong in contrast. Binary rows can "mainly show accidental arrangements of white space". Lighten the line, mute the contrast, drop the frame. The test is the third question in `SKILL.md`.
- **Colour in print.** His sentence about "a single color, or by a judicious mix of 2 colors" is about four-colour process printing, where dots of ink misalign on thin lines. It is not a limit on hues. The hub's cap of two is its own.
- **Resolution.** Sparklines work "at the level of good typography and cartography". Screens show them at a fraction of paper's resolution: fine for routine reading, and "for serious work, sparklines should be printed on paper".
- **Outliers.** A word-high line has little room. "Taking the logarithm of Y is a good way to plot highly skewed data"; a broken scale or a table may serve. A transform should "make sense in terms of the velocities up and down the time-series".
- **Block characters.** Of rows of Unicode blocks he says they are "awfully low resolution and easily prone to data distortion" and better than nothing only. Where they are all a medium allows, "every sparktweet should be accompanied by the beginning and the ending number in the time sequence".

## The Hub's Worked Example

`src/myproject/utils/sparklines.py` is one way to make the moves. It uses the standard library alone: a sparkline is a short piece of SVG in the colour of the text around it. Adoption is optional. Five functions, each returning markup with a `plain` form for a test to pin and for a medium that cannot draw. Two named colours, `ACCENT` and `SECOND_ACCENT`, are the only ones.

Tufte's examples are made for print. The example is also read on a dark page, and it meets that with no option to set. The line and the band take the text's own ink, so they follow the page. Each accent is a middle tone that a test holds to a contrast near 4 on a white page and on a dark one; a red made for print falls near 2 on the dark one. The band stays grey: a hue there would be a third colour, and would shout over the one mark the sentence is about.

| Move | Call | What `tests/unit/test_sparklines.py` holds |
|---|---|---|
| The line | `sparkline(values)` | One vertex per value; heights in proportion; one line of type high; the text's ink; nothing drawn but the line |
| The tie, and low and high | `sparkline(values, marks=["last"])` with `tied("6.6")`; a second tie as `marks={"last": ACCENT, "low": SECOND_ACCENT, "high": SECOND_ACCENT}` | A mark sits on its vertex. A place is an index or `"first"`, `"last"`, `"low"`, `"high"`; a place off the series is refused. Places given without a colour take `ACCENT`, and so does a tied number, so no caller types a colour |
| The band | `sparkline(values, band=(low, high))` | A light grey field behind the line, its edges at the heights of the two values; a band wider than the data is shown whole |
| The stack | `sparkline(values, scale=(least, greatest), width=5)` in the rows of `table(rows, header=...)` | One scale puts equal values at equal heights; a value off the stated scale is refused; a table has no frame and its rows have air between them |
| The short stack | `short_stack(estimate, plus, minus, fmt="{:.3f}")` | The upper bound over the lower; unequal bounds stay unequal; a negative distance is refused |
| The sentence | `prose("... {line} ...", line=..., now=...)` | A graphic goes in as markup and all else is escaped; the plain sentence is whole without its graphics |

Left to itself, a line's length is its total rise and fall measured in line-heights, kept between 2 and 14. That sets the slopes at about one to one, a plain form of Tufte's lumpy rule. Give `width` to override it, and give one `width` to every row of a stack.

Not built: the pile, the close-up in its place, and real among random. Binary rows are not built either.

**Reported back by the first repo to adopt it** (2026-12-10, eight notebooks, one builder each, nineteen word-sized graphics in all). The module is the same file in both repos but for its first lines.

- **Two features came back.** Values placed unevenly along a line (`at`), which that repo's own first sparkline had, and a line that breaks at a missing value (`None`), which one builder needed and worked around until it existed.
- **The floor on a line's length rose from two line-heights to four.** A steady rise banked to one in one is a square, and several builders called their lines faint or widened them by hand.
- **Builders stopped at one to three graphics a notebook**, against a brief that suggested three to six, and each gave reasons: a line that repeated the figure above it, a row that two numbers already said, a stack whose rows were flat. The three questions were used as written.
- **Exact values take no bounds.** Two notebooks state probabilities or shares that are counted, not drawn. Their builders refused to set a short stack and said in the sentence why none belongs. Only the one notebook with simulated nights gained one.
- **A sentence moved from text to markup changes its asserts.** An assert that pinned `str(sentence)` now pins its `plain` form.
- **Still missing**: a tie can sit only on a vertex, so a mean cannot be tied to a line of a distribution; there is no row of discrete counts; and a cell shows one rendered thing, its last line, so a sentence cannot sit in the middle of a cell.

**Where it is used.** The tour draws its four value functions as a stack on one utility scale. The case notebook draws the textbook formula against the package over 200 rates, sets a share with its bounds as a short stack, and sets River Bend's total across its flood record in a sentence, with a band that runs from third place's total to the leader's.

**What the first uses taught.**

- An assert caught a wrong sentence. The first draft of the tour's text said drive time loses utility fastest over its first minutes. The curve says the opposite, and the assert written beside the sentence failed until the sentence was corrected. A sentence about a shape needs its assert as much as a sentence about a number.
- One candidate was dropped. A stack of Airport Road's lead as each weight moved, on one shared scale, drew four nearly flat lines along the edge of a grey field: the field was the prominent effect and the data were not. Two numbers per row, where the lead begins and ends, already said it. That is the third question doing its work.
- One use is weak and was kept for a person to judge. River Bend's total differs from Rail Yard's by about a hundredth over most of the record, which is a twentieth of the line's height, so the reader cannot see the line cross the band's lower edge. The sentence says where it does.

## Where It Renders

| Medium | State |
|---|---|
| A notebook front end, inline SVG inside a `prose` sentence | Seen by the maintainer on 2026-11-23, one notebook in VS Code |
| An HTML report or page | Not tested |
| Markdown on a code host | Not tested. Expect inline SVG to be removed there; an image file per sparkline is the likely carrier |
| PDF export | Not tested |
| A short stack, as math markup or as superscript and subscript tags | Not tested. It is type and not a drawing, so expect it to survive where inline SVG does not |
| Plain text, a terminal, a commit message | No graphic: the sentence with its first and last numbers |

Gap G20 in `docs/gaps.md` holds this. A reader on Tufte's own page reported in 2011 that sparklines in a report "disappeared when moving between platforms" and on conversion to PDF, so the gap is an old one.

## What Is Not Settled

- **Three moves are not built.** The pile, the close-up in its place and real among random are described from Tufte's figures alone.
- **No person has seen the example in a front end.** The lead looked at the four uses as screenshots of the markup in a browser. A notebook front end may set the type, the table and the colours differently.
- **The short stack has one example.** Tufte's entry promises ways, in the plural, to present bounds; the print read here shows one.
- **The close-up's box.** How to draw it at the size of a word, and whether a sentence can hold it, is untried.
- **Binary outcomes.** Tufte's wins and losses are short ticks above and below a baseline, a full season in one row about 20 times as long as it is tall. His cluttered version sets them heavy and black; the repaired one is the same ticks thinner and grey. The kit has no such row, and the random check needs one.
- **The lumpy ratio.** The example uses the line's total rise and fall as its length. Tufte points to Heer and Agrawala, "Multi-Scale Banking to 45°" (2006), for a better way to compute it from the data and the typeface. Not read here.
- **Headings.** Tufte lists a headline among the places a sparkline can go. No example exists here.
- **The printed chapter.** This file quotes the 2004 draft and the comments. The book may word a sentence differently, and only the naming phrase has a page.

## Behind Tufte: Tukey

On p. 50 Tufte credits being "approximately right rather than exactly wrong" to John W. Tukey, "The Technical Tools of Statistics", *The American Statistician* 19 (1965), 23 to 28. The paper is behind a publisher's wall and was not read here, so whether it holds that wording is unchecked. Three things about it are known at second hand, each from a later writer who quotes it.

- **A kit, not a framework.** Tukey asked for "the essential erector-set character of data-analysis techniques, in which a kit of pieces are available for assembly into any of a multitude of analytical schemes" (quoted by McNamara, 2018). That is the hub's ruling on the display kit, sixty years early: small pieces a repo assembles, and no scheme imposed.
- **The eye is the resource.** "As yet I know of no person or group that is taking nearly adequate advantage of the graphical potentialities of the computer", and in exploration these would be "the data analyst's greatest single resource" (quoted by Few, 2006).
- **The better-known maxim is from another paper.** "Far better an approximate answer to the right question, which is often vague, than an exact answer to the wrong question, which can always be made precise" is Tukey's "The Future of Data Analysis", *Annals of Mathematical Statistics* 33 (1962), p. 13 by Wikiquote's citation. It says more than Tufte's line does. Tufte's is about precision: a line read to two digits beside a number given to five. Tukey's is about the question: an exact answer is no use if it answers the wrong one.

For a sparkline the two meet. The printed number is the exact answer to "what is it now?". The line is the approximate answer to the question a decision needs, "compared with what it has been?".

## Source

The maintainer printed the page to PDF on 2026-12-10 and placed it in `docs/design/hold/`, which git ignores. The lead read the whole of its extracted text that day: the chapter draft and every comment Tufte signed. The lead then rendered the pages as images and looked at the figures named in this file: the glucose progression, the stack with its note, the exchange-rate tables, the boxed close-up, both fund tables and the pile, the six lines of one series at six heights, the baseball season, the lumpy and spiky sunspots, the clutter pairs, and the framed and unframed rows. The figures in his comments after 2005 were seen at page size only, too small to read. "When everything is flashing, nothing is flashing" is inside the stack figure and not in the page's text. The random seasons are a live widget and the print does not hold them. A second print, of Tufte's notebooks page, supplied the history of sparklines and the short stacks; its text was read whole and the short-stack figure was read as an image. The naming phrase is not in the online draft at all; it rests on the book, p. 49, on the maintainer's reading.

From the book, on the maintainer's reading of 2026-12-10: the naming phrase, p. 49; "Placed in the relevant context, a single number gains meaning" and "The most common data display is a noun accompanied by a number", p. 47; "approximately right rather than exactly wrong" with its note to Tukey, p. 50. The Tukey passages are at second hand: Amelia McNamara, "Key attributes of a modern statistical computing tool" (arXiv 1610.00985), and Stephen Few, "The Surest Path to Visual Discovery" (Perceptual Edge), both read as extracted text; the 1962 maxim from Wikiquote's page on Tukey, through a fetch agent.

Still owed: the pages of the other quoted sentences, any the book words differently, and a reading of Tukey's 1965 paper itself.
