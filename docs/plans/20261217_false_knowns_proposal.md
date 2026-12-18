# Proposal: What the Framework Does About False Knowns

Status: proposal, for `code-reviewer` challenge. Author: proposer, 2026-12-17.

## Problem

Quigg's question, "What do we know that is not true?", names a cell the framework has no word for: the false known, a line the repo holds as known that is not true. The lead's section in `maintaining-the-common-operating-picture` names it and lists the rules that catch a false known one at a time. This proposal answers the question that section leaves open: should the framework do anything more, and what is the smallest thing?

The lead's working guess was that most false knowns were true of their collector's universe and read as true of the whole system, so the `universe` field is the defence and the only missing piece is that nobody reads the catches together. The evidence below breaks the first half of that guess and supports a narrower version of the second.

## Evidence: the false knowns in the hub's records

### Where I looked, and where I did not

Looked, in full: all 24 rows of `docs/gaps.md`; the `## Claims` tables and overclaim counts of the sessions from 2026-10-01 on that carry a standing-fact catch (20261004, 20261005, 20261006, 20261022, 20261116, 20261122, 20261216 read for the relevant rows); `EXAMPLES.md`; the `docs/tasks.md` lines that matched "false", "refuted", "stale", "inert", "this box", "baseline", "clean", "overclaim".

Looked, by count line only: the overclaim counts in the other 2026-10-01-and-later session docs (20261001, 20261002, 20261030, 20261104, 20261109, 20261114, 20261117, 20261123, 20261210, 20261213), whose Claims tables report 0 catches or this-turn catches.

Not looked: pre-October session docs except through `docs/tasks.md`; the bodies of `docs/reviews/` except by grep for the radar chart; Appendix A of the 20261001 and 20261002 sessions (16 and 5 refuted lead claims, mostly this-turn claims, which `verifying-claims` governs); CONOP status logs; `CHANGELOG.md`; git history beyond three `git log -S` probes; every sibling repo. So 15 is a floor from a partial read, and the sample holds only false knowns that someone caught and wrote down. A false known nobody has caught is invisible here, and the longest-lived ones are likelier to be uncaught.

Excluded as not a standing fact: lead overclaims about what a turn changed ("the test module is 70 lines", "twelve repos", `20261114_notebook_tour_rollout.md:88`, `20261116_case_notebooks_and_the_confidence_section.md:102`).

### Table 1: 15 false knowns in the hub's own records

Age is the span from when the line was held to when it was caught. "Class" is explained in the next section. "Silent" marks a line that was a pass, a clean, a zero or an absence of alarm. "Rule" names the rule of the current text that should have caught it sooner; "none" means no rule asks the question. Rules 1 to 8 date from 2026-10-04 (the skill's merge on 2026-10-04, `20261004_common_operating_picture_at_the_hub.md`, Summary), so rows before that date were held when no rule existed.

| # | Believed | Age | Caught by | Class | Silent | Rule that should have caught it | Cite |
|---|---|---|---|---|---|---|---|
| 1 | `CONTEXT.md` and `LANGUAGE.md` named the 2026-04-21 propagation as the latest; `README.md` said 189 tests, 4 agents | 76 days (cycle of 2026-07-20 to 2026-10-04) | A sweep of the orientation surfaces, 2026-10-04 | H | no | Rule 3 (motion and horizon) | `20261004_common_operating_picture_at_the_hub.md:46-48`; `tasks.md:221` |
| 2 | `/pcc` check 5 read clean: no living doc cites a missing path | 95 days (2026-05-19 to 2026-08-22) | A directory pass | U | yes | Rule 2 (universe) and rule 8 | `tasks.md:99` |
| 3 | The check-5 baseline of zero showed the check worked; a 4-character extension cap truncated `.geojson` and reported false MISSING | Not traced, ends 2026-08-17 | A canary port in a sibling repo | U | yes | Rule 2; verifying-claims rule 3 ("a check that can fail") | `tasks.md:153`, `tasks.md:87` |
| 4 | The propagation roster lists 19 consumers | From roster creation (not traced) to 2026-08-28 | Discovery on one box found 4, then 9, a deeper scan 13 | U | no | Rule 2 (universe: one box) | `tasks.md:91`; `propagation-protocol.md:87` |
| 5 | A task line said "this box" holds five repos and the hub names three that are absent | Written elsewhere, read as current until 2026-10-05 | `test -d` on Nidhogg | U | no | Rule 2 (universe unnamed) | `tasks.md:62`; `20261005_overwatch_traversal_and_sextant.md:182` |
| 6 | Two boxes each numbered the same WHETSTONE sessions "1 and 2"; the window count was believed settled | Days, 2026-08-27 to 08-28 | Reading both boxes' logs | U | no | Rule 2 (universe); rule 6 (disagreement is a change event) | `tasks.md:59` |
| 7 | The shipped audit hook's glob was inert on nested packages | About 3 months (May to 2026-08-30) | A live run during the propter bootstrap: the defect belonged to a consumer's copy, not the shipped script | P | no | Rule 2 (subject identity) | `tasks.md:90` |
| 8 | The hook's fallback grep, proved by a pipe test, covered template-layout repos | 5 weeks | A blind mutation review, 2026-10-06 | U | yes | None | `20261006_agent_eval_catchup_and_dispatch.md:57,117` |
| 9 | The audit log is the deterministic evidence of test-first work | 97 days (2026-05-19 to 2026-08-24) | Building a module through Bash: log empty, discipline followed. The log checks that a test partner exists, never the order (G1), and never sees Bash (G2) | P | yes | None | `tasks.md:58`; `gaps.md` G1, G2; `ENFORCEMENT.md:55` |
| 10 | The radar chart passed review | 265 days (2026-03-26 to 2026-12-16) | The lead reading the six principles: swapping two spokes moves a site from second-largest to smallest | P | yes | None | `reviews/20260326_decision_science_waves_2_3_review.md:19`; `20261216_minard_and_the_six_principles.md:30,48`; `gaps.md` G24 |
| 11 | The docs say `cleanupPeriodDays` set to `0` turns deletion off | Hours, 2026-10-05 | Two blind reviewers, before anything acted | C | no | Rule 2 (collector) | `20261005_overwatch_traversal_and_sextant.md:82`; `tasks.md:82` |
| 12 | Nothing has gone to origin | Minutes, 2026-10-01 | A re-check of the remote after a fetch (another machine had pushed) | H | no | Rule 3 (a cache has an age) | `tasks.md:82`; `20261002_backlog_cycle_private_terms_and_release_drafts.md:148` |
| 13 | A sibling's standing rule "run the unit tests only" meant no network | Not traced, ends 2026-11-16 | Counting blocked socket calls | P | yes | None (verifying-claims rule 3 covers a claim made in-turn) | `20261116_case_notebooks_and_the_confidence_section.md:186` and "A rule that was wrong" |
| 14 | Re-checking Anthropic's guidance "annually" is enough | 307 days (2025-12-18 to 2026-10-22) | Six capture pairs: changed every month | H | no | Rule 3 (the declared horizon was never tested) | `gaps.md` G13; `SKILLS_FRAMEWORK.md:365` |
| 15 | `DISPLAYS.md` said a kit colour is darker than the grey beside it | Hours, 2026-11-22 | A reviewer, with a four-group chart | U | no | Rule 2 (a claim about a class from the few cases tried) | `20261122_notebooks_that_draw_their_claims.md:101` |

### Table 1b: three more, imported from siblings (anonymized in `EXAMPLES.md`)

These come from other repos and sit in the hub only as receipts. They are listed so the classification has a larger sample, and they are not in the count of 15.

| # | Believed | Caught by | Class | Silent | Cite |
|---|---|---|---|---|---|
| E1 | A config sentence about a nightly timer's checkout | The next session building on it, on one box | H | no | `EXAMPLES.md:9-14` |
| E3 | Coverage 44.1% was a point | Later reading of what the billing source was: an upper bound | P | no | `EXAMPLES.md:31-42` |
| E9 | A fetch matching no object reported clean; a mutation battery reported zero survivors, three times, all wrong | Someone else's probe | U | yes | `EXAMPLES.md:93-102` |

Records the evidence does not support as false knowns, so they are not counted: G23 (566 against 528 tests; nothing traced), G19 (Tufte attributions found at second hand only; unproven either way), G8 and G12 (estimates, one half measured), G6 and G15 (restated, not refuted).

## Classification, and what happens to the guess

Four classes, assigned by the reading, not by the cause of the error:

| Class | Meaning | Rows | Count |
|---|---|---|---|
| U, universe | The collector's enumeration was read as the whole system, or one sample as the population | 2, 3, 4, 5, 6, 8, 15 | 7 |
| H, horizon | A line with no declared motion, or a declared horizon never tested | 1, 12, 14 | 3 |
| P, property | The collector measured something other than what the reader took it to measure: a copy for the original, a partner-exists check for test-first, a returns-a-Figure check for a sound figure, a folder name for "no network" | 7, 9, 10, 13 | 4 |
| C, collector | The collector was unreliable | 11 | 1 |

Three findings.

**1. The guess fails as stated.** Seven of 15 rows are universe errors, which is 47 percent and not "most". Universe is the most common single class and the one with the cheapest defence, since rule 2 already carries the field and rows 4, 5 and 6 are exactly what it was written for. But only 2 of the 7 rows older than 30 days (rows 1, 2, 7, 8, 9, 10, 14) are universe errors. Behind row 14 (307 days), the three oldest (rows 10, 9 and 2) were a pass, a clean log and a clean check.

**2. The better predictor of a long life is silence.** Six rows (2, 3, 8, 9, 10, 13) were a pass, a clean, a zero or a quiet log. Four of them (2, 8, 9, 10) sit among the 7 oldest rows. A universe error that produces a wrong number gets caught soon, because someone measures again. A collector that never fires gives nobody a reason to look. This is the same shape as `EXAMPLES.md` case 9 and rule 8's "never report clean", and `tasks.md:90` states it in a sentence nobody carried into a rule: "a check whose baseline is zero only because the corpus is shallow has not been tested, it has been unexercised."

**3. The rules did poorly on what came after they existed.** Of the 6 rows held or caught after rules 1 to 8 landed on 2026-10-04 (8, 10, 11, 13, 14, 15), the current text should have caught 3 sooner on a generous reading (rows 11, 14, 15) and had no question to ask on 3 (rows 8, 10, 13). All three misses are silent P or U rows.

**The second half of the guess partly survives.** Nobody had read the catches together: the register holds none (no gap row is a refuted known), and the catches live in session prose, task lines and review files. Reading them together found the silent cluster in one pass. It also found a lesson written three times and recurring: "unexercised baseline" at `tasks.md:90` and `tasks.md:153`, and "a pipe test proves the branch it took" at `20261006_agent_eval_catchup_and_dispatch.md:117`. Row 8 and row 13 happened after it was written. A lesson in prose that no rule carries does not reach the next writer.

**Every catch came from a second reader or a second collector.** In all 15 rows the thing that caught the false known was not the thing that produced the line: a directory pass, a canary in another repo, a mutation review, a live run, a socket counter, two blind reviewers, a different box. None was caught by a field on the line itself. The fields in rules 2 and 3 are read by the writer of the line, who already believes it.

**Survivorship caveat.** The sample over-represents catches that left a record. If silent errors are also the ones nobody catches, the true share of class P and silent rows is higher than 6 of 15. The classification is mine alone; a second reader should re-sort it.

## Approaches Considered

### Approach A: Name it and stop

The lead's section stands. No rule changes.

- Cost: nothing in `CLAUDE.md`, no test, no entry, no upkeep.
- Catches from Table 1: none sooner. The section tells a reader to look for false knowns and gives them no new question to ask of a line.
- Risk: low. It leaves rows 8, 10 and 13 uncovered. Six rows were held or caught in the 10 weeks since 2026-10-04 and 3 of them (8, 10, 13) had no rule to ask the question; that is the argument against stopping here.

### Approach B: One clause in rule 2, for lines that report an absence, a pass or a zero

Add to rule 2 one sentence: a measurement that reports an absence, a pass or a zero names one input the collector would have flagged, and says whether it has been shown to flag it. The clause is the standing-fact twin of verifying-claims rule 3 ("a check that can fail"), which governs a check made this turn. It covers a clean read from an earlier turn, which is what rows 2, 8, 9, 10 and 13 were.

- Cost in `CLAUDE.md`: Picture Style item 2 grows by about 20 words in the same line. `CLAUDE.md` is 213 lines against a guideline of under 200 (`tasks.md:37`), so the clause must not add a line.
- Cost in the skill: one sentence in `SKILL.md` rule 2, one paragraph and one example in `EXAMPLES.md` (check 5 and the hook fallback are the two cases). The skill's version moves to 0.1.3.
- Cost in tests: one pin that the clause sits in both the skill and the `CLAUDE.md` copy, if a pin for the kernel's ambient copy exists. I did not check whether it does.
- Upkeep: none per session. The cost lands when a line is written, not when it is read.
- Catches: rows 2, 3, 8, 9, 10, 13 would each have prompted a question at the time: what would this have flagged? Row 2: a directory reference. Row 8: a template-layout import. Row 9: a horizontal slice, which is G1 exactly. Row 10: a misleading chart, which the review's check could not flag. I have not tested that a writer who asks the question answers it correctly; that is the falsifier below.
- Misses: rows 1, 4, 5, 6, 7, 11, 12, 14, 15, which rules 2 and 3 already address, or which were fixed structurally on 2026-10-04 (`test_no_orientation_surface_keeps_a_drifting_count`).
- Risk: low to medium. The clause could become a ritual sentence ("would have flagged: a failure"), which is the decorative failure the skill's own list names. The defence is that the answer is a concrete input, and a reviewer can reject a vague one.

### Approach C: Tag each catch and sweep its collector (bold)

When a standing line is caught false, the catcher adds a `REFUTED` row to the `## Claims` table of that session (the marker already exists: `20261116_case_notebooks_and_the_confidence_section.md:186`), names the collector and a class from U, H, P, C, and rule 6 gets a named cause: a catch is a cause to sweep the other lines that collector produced. `tasks.md:99`, the check-5 re-baseline, is this move done once by hand.

- Cost in `CLAUDE.md`: none if the clause lives in `/session-end` and the skill. Cost of one clause in rule 6 if the cause is added to the kernel.
- Cost in tests: a pin that a `REFUTED` row in a Claims table names a collector, in the style of `test_gaps.py`.
- Upkeep: about one row per catch, at the session that catches it. Zero when nothing is caught.
- Catches from Table 1: rows after a first catch from the same collector, such as 3 after 2, 5 after 4, 9 after 7 or 8. About 3 rows, each by days to weeks. It does not catch a first false known.
- Risk: medium. It adds a vocabulary (four classes) that this proposal invented from 15 rows and one reader.

### Approach D: A periodic read of the catches (the lead's candidate c)

Read superseded lines, overclaim counts, refuted rows and falsifier results on a cadence.

- Cost: a scheduled read, roughly one session in five, plus a decision on where it is recorded.
- It conflicts with rule 6 ("never for comfort") unless it fires on a named cause. A cadence is not a cause. I do not recommend changing rule 6; the cases show that re-measuring for comfort is the opposite of what caught anything.
- Catches from Table 1: this proposal is the one pass. Repeating it on a cadence would catch recurrences only after they recur.
- Variant that survives rule 6: a read that fires when five new standing-fact catches have accumulated since the last read. That is a named cause. Its cost is one counting command, and it needs approach C's `REFUTED` marker to count anything.

### Approach E: A ninth kernel rule, independence

State: a pass, a clean or a zero from the collector that wrote the line is unexamined until a collector with a different universe or a different positive control reads it. This is the finding that every one of the 15 catches came from a second reader.

- Cost in `CLAUDE.md`: a ninth line of kernel in every consumer, against a file already over its guideline.
- Catches: in principle all silent rows, but a rule that asks for a second collector asks for work the writer cannot do alone, and no rule exists today for who runs it.
- Risk: high. The `EXAMPLES.md` case 9 sentence ("a zero from the author of the change is unexamined until someone else's probe says otherwise") already holds this in the sidecar. Promoting it to the kernel is a bet that agents read the sidecar's rule when they do not read the sidecar.

## Recommendation

Adopt Approach B, and leave rule 6 and the kernel's count at eight. The cases that lived longest were silent passes from collectors never shown to fail, and the framework has a field for the universe of a measurement but none for what a silent measurement could have caught. One clause in rule 2 and one example in `EXAMPLES.md` supply it for the price of a sentence and no new line in `CLAUDE.md`.

Do not add a periodic read. Table 1 is the read, done once on a named cause: the lead's question. Rerun it when five standing-fact catches have accumulated, which needs the `REFUTED` marker in Claims tables; the marker costs nothing and can be adopted without the rest of approach C.

Trade-offs, plainly. B does not catch universe errors, H errors or a collector that lies, and I think rules 2 and 3 already cover them in text, with 3 post-skill rows against that claim (11, 14, 15) to show how thin that cover is. B asks the writer to produce the input that would have flagged the line, and a writer who believes the line will pick an easy input.

### The observation that would prove it wrong

Both conditions are over the next 5 session docs that carry a `## Claims` table after the clause lands:

1. If a standing-fact catch in those sessions reads an absence, a pass or a zero whose line already named a flagged input and showed the collector flagging it, the clause did not prevent the silent failure it targets. One such case refutes the clause as sufficient; two refute it as useful.
2. If those sessions record at least 3 standing-fact catches and none is class P or silent, the silent cluster was an artefact of the old sample and the clause answers a question nobody is asking.

If condition 2 holds, revert the clause; if condition 1 holds twice, replace it with approach E.

## Open Questions

- Does a pin exist that keeps the `CLAUDE.md` Picture Style copy in step with the skill's kernel? If not, B adds a drift risk the skill's own rule 1 warns about.
- Should the 15 rows be re-sorted by a second reader before B is adopted? The classes are one reader's, and row 9 could be class U (the log's universe is Write and Edit).
- Where do standing-fact catches get recorded so the five-catch trigger can count them? `REFUTED` in Claims tables exists once (`grep -n REFUTED docs/sessions/*.md` printed 1 line); the register has no refuted-status form, and `test_gaps.py` rejects any Status outside `open`, `closed`, `superseded`.
- Rows 4 and 5 show the roster and a task line were true of a box. Does the framework want a field that names the box in every line that states a count, or is rule 2's universe enough once someone writes it?
- The date arithmetic in the age column was computed with `date -d`: 76, 95, 97, 265 and 307 days (the 2025-12-18 start is the snapshot date at `SKILLS_FRAMEWORK.md:365`). Rows with "not traced" have no verified start.
