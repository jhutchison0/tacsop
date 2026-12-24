# MINARD: Six Principles, One Map

**Status**: draft, 2026-12-16. A work in progress, kept here while we go on learning about visualization and design.

Sidecar to `SKILL.md`. An essay for a person who wants the reasons behind the rules. Nothing here is a rule: the kernel is in `SKILL.md`, the tests are in `RULES.md`, and where this file and those differ, those win.

Edward Tufte teaches the design of evidence from one map: Charles Joseph Minard's 1869 drawing of the French army's losses in Russia. He reads it through six principles in *Beautiful Evidence* (2006, pp. 122 to 139) and again in his course. The six principles and the choice of map are his. The reading below follows his course in our words, adds what we found on the sheet ourselves, and says which is which. We want to follow his example, so each section ends with what we do about it. Read the book for the real thing.

## The Idea Under the Six

Tufte's claim is that the rules of good display are not matters of taste. They come from the rules of good thinking. A person weighing evidence asks what it compares to, what caused it, what else was going on, and where the numbers came from. A display exists to help with that work, so it should be built to answer the same questions. In his words, "the purpose of an information display is to assist reasoning about the content" (course, 2:00).

That is why the principles apply to a map from 1869 and to a chart drawn this morning. They do not mention charts. They describe a careful reader.

## The Map

![Minard's 1869 map. A wide tan band runs from the Niemen river east to Moscow and narrows as it goes. A thin black band runs back west. Under the black band, a line chart of temperature is tied to it by vertical lines.](minard_1869.png)

*Charles Joseph Minard, "Carte figurative des pertes successives en hommes de l'armée française dans la campagne de Russie, 1812-1813", Paris, 20 November 1869. Public domain; scan from Wikimedia Commons (`File:Minard.png`), reduced here to 16 colours.*

The tan band is the army going in, and the black band is the army coming out. The width of each is the number of men: one millimetre for ten thousand. The army enters at the left with 422,000. It reaches Moscow, at the right, with 100,000. It comes back to the left edge with 10,000.

Minard was a civil engineer, retired from the French corps of bridges and roads. He was 88.

## 1. Show Comparisons

**Tufte's principle**: "Show comparisons, contrasts, differences" (p. 127). He calls comparison the basic task of data analysis. However large the data, the question underneath is "compared to what?" (course, 1:39).

**On the map**: at the left edge the two bands lie almost together, 422,000 beside 10,000. One man in 42 came back. No sentence on the sheet says so. The reader sees it, because both bands are on one scale and the end of the story is drawn beside its start. The same comparison is available at every town the army passed twice.

**What we do**: rule 6. Name the comparison the display exists for, then put its two sides close together and on one scale.

## 2. Show Causes

**Tufte's principle**: "Show causality, mechanism, explanation, systematic structure" (p. 128). A count of the dead says what happened. Anyone who wants to act needs to know why, and to act on a cause they must first see it. He says any thinking about policy or intervention "is and must be causality thinking" (course, 2:04).

**On the map**: the bands alone, Tufte says, show only where the bad news was. So Minard hung a temperature chart under the retreat and tied it to the route with vertical lines. The reader can stand at a place, look at the width of the band, and drop straight down to the cold: 30 degrees below zero on 6 December, on the Réaumur scale, which is about 37 below in Celsius. A note in the corner does the same work in one line: the Cossacks cross the frozen Niemen at a gallop.

**What the map does not settle**: Tufte calls temperature a "possible" cause on the sheet, and he also says winter beat the army more than the Russians did. The sheet's own numbers support the hedge better than the verdict. This count is ours:

| Where the men were lost | Men | Share of the 412,000 |
|---|---|---|
| Main column, before Moscow (340,000 to 100,000) | 240,000 | 58% |
| Polotzk column, on the way in (60,000 to 33,000) | 27,000 | 7% |
| All the rest: the retreat, and the small northern column | 145,000 | 35% |

The 340,000 is the 422,000 less the two columns that turned off. About two thirds of the loss is drawn in tan, and the temperature chart covers none of it. Nor does the cold lead the retreat. On the stretch into Dorogobouge the returning column is down from 100,000 to 55,000, and that stretch ends at the first labelled reading below zero, 9 degrees on 9 November.

None of this makes the map wrong. It shows how much a well-placed variable can persuade. Two lines drawn one above the other look like cause and effect whether or not they are. The design makes the claim easy to see, and the same numbers on the same sheet let a reader test it. That second part is the one to copy.

**What we do**: where a display supports a decision, show what drives the result beside the result (`RULES.md`, Scope Notes). Then ask which part of the result the driver does not reach, and say so.

## 3. Show More Than Two Variables

**Tufte's principle**: "Show multivariate data; that is, show more than 1 or 2 variables" (p. 130). Anything worth explaining has several things going on at once. A display of two of them has already decided that the others do not matter.

**On the map**: Tufte counts six. The size of the army is one, its position takes two, its direction is the fourth, and temperature and date are the fifth and sixth. They sit on a flat sheet with no strain, because each has the form that suits it: size is a width, position is a position, direction is a colour, and temperature is a line on its own scale. Nobody needs to be told that the map has six dimensions. The reader only sees an army.

**What we do**: if a third variable would change how the first two are read, show it. The number of variables is not a score. The test is whether the reader would decide differently without one.

## 4. Put Words, Numbers and Pictures Together

**Tufte's principle**: "Completely integrate words, numbers, images, diagrams" (p. 131). Readers do not care which tool made each piece. Evidence gets split into a page of text, a page of numbers and a page of pictures because of the software that made it, and the reader pays for the split. He takes the point as far as the computer desktop, which sorts our information by the application that owns it (course, 2:08 to 2:13).

**On the map**: two paragraphs sit on the north of Russia. A chart hangs from the map. The number of men is drawn as a width and also written across the band, so the eye gets the shape and the reader gets the figure. Towns are named where they stand. The codes to learn are two colours and a width, and the paragraph above the map explains both.

**What we do**: rule 2, and the writing-with-data-graphics skill, a hub draft, for a graphic inside a sentence. Print the number on the mark. Put the explanation where the question comes up.

## 5. Document the Evidence

**Tufte's principle**: describe the evidence in full: title, authors, sources, scales, and the issues a reader should know about (p. 132). Documentation is how a reader decides whether to believe the rest. He adds a duty for presenters: link to the data, and to a code book that works. Refusing to show the data is a sign of cherry-picking (course, 2:16 to 2:18).

**On the map**: the documentation comes first, above the army. It gives the subject, the maker and his post, the place and the date. It names five sources: Thiers, Ségur, Fezensac, Chambray, and the unpublished diary of Jacob, a pharmacist with the army. It gives a scale for the men, and scales for distance and temperature stand beside what they measure.

The last sentence is the best one. Minard says that to make the shrinking easier to see, he drew the corps of Prince Jérôme and Marshal Davout as if they had marched with the main army throughout. They had not. He changed the data to make the picture clearer, and he said so on the picture, with the reason.

**What we do**: rule 7. Title, source, units and scale go on the figure. Beside it go the three things Minard also gave: who made it, what was done to the data, and where the data can be found.

## 6. Content Counts Most

**Tufte's principle**: "Analytical presentations ultimately stand or fall depending on the quality, relevance, and integrity of their content" (p. 136). The best way to improve a display is to get better evidence. He concedes that the sentence is loosely put, since it could be a rule or a finding that could be tested (course, 2:19 to 2:20).

**On the map**: Minard says nothing about his design. The title is about losses of men. Tufte points out that Napoleon's name appears nowhere on it, and says he took twenty years to notice. Tufte reads the sheet as a protest against war by a man who hated it. Whatever Minard's motive, the choice is on the paper: the subject is the soldiers.

**What we do**: rule 8. If a figure is dull, look for better data before a better chart.

## Our Own Figure, Read the Same Way

It would be easy to admire Minard and change nothing. So here is the `radar_chart` from this template's decision package, as its tour notebook draws it: four sites for a supply depot, four criteria, invented numbers. Each site is a coloured outline, and each spoke shows what one criterion adds to that site's total.

| Principle | What the radar chart does |
|---|---|
| 1. Comparisons | Weak. Its question is which site is best, and the totals are not on it. The eye compares areas, and area depends on the order of the spokes. |
| 2. Causes | Half. It shows each criterion's share of the result, and not the raw measurement or the weight behind it. |
| 3. Several variables | Yes: four criteria for four sites. |
| 4. Integration | Weak. Names are in a colour key off to the side, and no value is printed on a mark. |
| 5. Documentation | Weak. A title and a scale with no unit. No source, no weights, no author. |
| 6. Content | Sound. The data are worth showing, and the design hides them. |

The area fault is the serious one. Swap two spokes, storage and drive time, and River Bend goes from the second-largest shape to the smallest. No number changed.

The figure holds sixteen values, so the skill's first question applies: would a table do? It would. Each cell gives the raw measurement, then the points it adds:

| Site | Total | Cost, $ thousand a year (up to 0.30) | Drive, minutes (up to 0.30) | Storage, pallets (up to 0.20) | Flood-free years of 30 (up to 0.20) |
|---|---|---|---|---|---|
| Airport Road | **0.763** | 560: 0.170 | 35: 0.259 | 2,600: 0.143 | 30: 0.191 |
| River Bend | **0.696** | 340: 0.280 | 18: 0.290 | 1,800: 0.111 | **19: 0.015** |
| Rail Yard | **0.692** | 780: 0.060 | 22: 0.284 | 4,200: 0.185 | 27: 0.164 |
| Old Mill | **0.640** | 620: 0.140 | 48: 0.226 | 2,200: 0.129 | 26: 0.146 |

*Invented data: `depot_sites.yaml` and `depot_model.yaml` under `tests/fixtures/tour/`, scored by `MAUTScorer`. Points are utility times weight, and "up to" is the weight. Nothing was filtered.*

Now the cause is beside the result. River Bend is the cheapest site and the closest, and it loses because it floods: 11 years in 30. The table also invites the next question, which is how much the flooding would have to improve. The model answers it: at 24 flood-free years in place of 19, River Bend wins. That sentence is worth more to the person choosing than any of the outlines.

A table will not always win. With forty sites, or where the pattern is the point, draw it. The six questions stay the same.

## Six Questions to Ask of Any Display

1. Compared to what?
2. What drives this, and which part does the driver not explain?
3. What else was going on that would change the reading?
4. Does the reader have to leave the picture to understand it?
5. Who made it, from what, and what did they do to the data?
6. Is the evidence good enough to be worth drawing?

## Sources, and What Is Still Unchecked

- **The map**: read directly from the scan for this essay. The counts, dates, sources and Minard's note on the two corps are from the sheet, and the translations are ours.
- **The course**: Tufte's online course, 1:39 to 1:41 and 2:00 to 2:20, read from the video's captions. Times are to the minute in which the passage begins.
- **The book**: not read for this essay. Page numbers are the ones Tufte gives aloud in the course. The wording of principles 1 to 4 comes from pages that quote the book (`RULES.md`, Sources), and principle 6 matches what he reads aloud. On 2026-12-16 a reader who knows the book and the course read this essay and found that the three agree. The wording has not yet been checked page by page against pp. 122 to 139; until it is, treat it as secondary, and expect the book to hold arguments this essay lacks.
- **Ours, not Tufte's**: the table of losses and the caution drawn from it, the point about the two corps, the reading of the radar chart, and the six questions.

## See Also

- `RULES.md`: the tests. Rules 6, 2, 7 and 8 carry principles 1, 4, 5 and 6; the Scope Notes carry 2 and 3.
- `EXAMPLES.md`: short before-and-after pairs, one rule at a time.
