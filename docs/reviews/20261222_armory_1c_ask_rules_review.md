# Review: ARMORY 1c, Ask Rules

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Config review

**Verdict: GO-WITH-FIXES.** 0 Critical, 5 Warning, 6 Suggestion.

**Reviewed**: `main..384532f` on `topic/armory-ask` (`d13bf2d`, `689dc2b`, `384532f`), in a clone.

The four rules match what the test says they match, the test fails when they change, and every number in the log agrees with the saved output it came from. W1 is a one-line rule change, best made before the merge. W2 can only be done after it. W3 to W5 are text.

---

## Warnings

### W1. `git -C * clean*` stops ordinary commands, and no record says so

**Where**: `.claude/settings.json`, second ask rule; `tests/unit/test_permission_rules.py`, `test_an_ordinary_command_does_not`.

**What**: `*` matches any text, spaces included. So the rule stops every `git -C` command that holds a space and then "clean" anywhere: a commit message, a branch name, a file name. Finding W3 of the plan review warned of this. The new log entries do not mention it. The test's ordinary case is `git commit -m 'clean up'`, without `-C`, which no rule could stop, so the known false stop looks covered.

**Why it matters**: agents often use `git -C`, and 30 of this repo's 349 commit messages contain " clean". A prompt on a commit teaches the user to approve without reading. The cost today is low: of 31 `git -C` calls in this machine's transcripts, none would have been stopped wrongly.

**Fix**: require a flag after `clean`, and pin the ordinary case.

```json
"Bash(git -C * clean -*)"
```

This loses two spellings. Bare `git -C sub clean` deletes nothing by default, because git refuses without `-f`. `git -C sub clean build -f`, with the path first, would run without asking; add it to the gap list. The narrower rule matches a subset of the old one, so 0.21 still holds as a ceiling.

Evidence: both patterns under the test's own matching:

```
command                                          clean*  clean -*
git -C sub clean -fd                             True    True
git -C sub clean -n                              True    True
git -C sub clean                                 True    False
git -C sub clean build -f                        True    False
git -C sub commit -m 'Tidy: clean up logs'       True    False
git -C sub checkout clean-branch                 True    False
git -C sub log --oneline -- clean.py             True    False
```

`git log --format=%H --grep=' clean' | wc -l` → `30`; the same with `' clean -'` → `0`. `git -C <new repo> clean` → `refusing to clean`, exit 128.

### W2. Only one of the four rules has been seen to prompt

**Where**: task 1c's Standard, "One live prompt observed"; the OVERWATCH entry, "The hub now asks before `git clean` (with or without `-C`), `mc rm`, and `uv cache clean`".

**What**: 0b observed `Bash(git clean*)` from `.claude/settings.local.json`, before this branch existed. The other three rules, and all four as loaded from `.claude/settings.json`, are tested against a Python model of the matcher. That is "tested", not "observed" (Claim Style rules 1 and 2). The `-C` rule carries the most doubt, because it has a `*` in the middle.

**Fix**: after the merge, open a new session in the hub and have the agent run three harmless commands: `git -C . clean -n`, `uv cache clean --help`, and `mc rm --help`. Each should ask. Log the result with the mode and version. Until then, the entry should say which rule was seen.

UNVERIFIED: whether the three prompt; that needs an interactive session.

### W3. The gap list leaves out the likeliest missed spellings of the three commands

**Where**: `test_a_known_gap_still_runs_without_asking`; the log's "records seven commands that still run without asking".

**What**: four of the seven recorded gaps are other commands (`rm`, `git add`, `git commit`, `find`), two are neighbours (`mc rb`, `uv cache prune`), and one is a spelling (`/usr/bin/git clean`). These spellings of the three commands also pass, and nothing records them:

| Shape | Example |
|---|---|
| Global flag first | `git -c a.b=c clean -fd`, `git --no-pager clean -fd`, `mc --json rm …`, `uv --cache-dir X cache clean` |
| Inside another program | `bash -c 'git clean -fdx'`, `sudo git clean -fdx`, `git submodule foreach git clean -xfd` |
| On another host or in a container | `ssh host 'mc rm …'`, `docker exec c mc rm …` |

**Why it matters**: the last row is the one to weigh. A bucket deletion run over `ssh` or in a container never reaches the `mc rm` rule.

**Fix**: add one case per shape to the gap test: `git -c a.b=c clean -fd`, `bash -c 'git clean -fdx'`, and `ssh host 'mc rm --recursive --force a/b'`.

Evidence: `prompts()` returns `False` for all nine. The docs agree on the shapes: `Bash(git push *)` doesn't stop `git -c push.default=current push`, and `Bash(rm *)` doesn't stop `bash -c 'rm -rf build/'`; `docker exec` is named as not stripped. `git --no-pager -C <dir> clean -n` and `uv --offline cache dir` both ran, so those programs accept a flag first. `mc` is not installed here, so its flag order is from memory.

### W4. The count cannot be re-run from the repo, and its evidence line names one script where three ran

**Where**: ARMORY log, "0c on Nidhogg", Evidence sentence; Appendix A3; the OVERWATCH entry.

**What**: the entry cites "a script on standard input" and "the same script on Muninn". The figures come from three: `ask_count.py` (1.55, 624 sessions), `narrow.py` (the table), and `three.py` (0.21). All three sit in a session scratchpad that will be cleared. Appendix A3 still holds the every-project script that the same entry says hides the answer, and an earlier entry says to use it for any replay.

These claims carry neither an `Evidence:` line nor `UNVERIFIED`:
- "raises the mean only to 0.21" (ARMORY log)
- "no line of the README block prompts" (ARMORY log; I checked it, and it is true)
- every figure in the OVERWATCH entry, whose neighbours in that log carry evidence lines

**Fix**: add `narrow.py` to the log or an appendix as A3's successor, with the four shipped rules as one of its sets. Name it in both entries. If that is too long, record the two changes that turn A3 into it: the filter on the project folder's name, and dropping heredoc bodies.

### W5. The 2.97 behind the open hook decision assumes a hook that traces shell variables

**Where**: `docs/tasks.md`, the new P2 task; the third row of the log's table.

**What**: `narrow.py` counts `rm -rf "$T"` as temporary when `T` was set from a temp path earlier in the same command. A hook that reads only the literal path would ask. With that tracing switched off, this machine's mean doubles, from 3.00 to 6.25. The task says "a hook that let temp and cache folders through would come to about 2.97 (est.), just under the bar of 3". The user will decide on that sentence, and a simple hook would not meet it.

**Fix**: add to the task: "2.97 needs a hook that follows variables set in the same command; one that reads literal paths scored about twice as high on Muninn."

The same caution applies to "about three quarters of the recursive deletes counted were temp-folder or cache cleanup". `narrow.py`'s saved output gives 75%. `ask_count.py`, which traces nothing, gives 58% (211 of 364).

Evidence: `narrow.py` with its two variable-tracing lines emptied, both run on Muninn in the same minute:

```
as run:           C B + rm outside temp  sessions=8 prompts=24 mean=3.00 over3=1
without tracing:  C B + rm outside temp  sessions=8 prompts=50 mean=6.25 over3=3
```

---

## Suggestions

**S1. Say which way the test's model is wrong.** The docstring says "close, not identical". It misses what Claude Code strips first (`timeout 60 git clean`, `FOO=1 git clean`, `do git clean`, `xargs git clean`), so a command that does prompt could be recorded as a gap and pass. It also splits inside quotes, so `git commit -m 'notes; mc rm later'` reads as a prompt. None of the seven recorded gaps is affected. One docstring sentence is enough.

**S2. "Still runs without asking" is more than the test shows.** The test shows that no ask rule matches. In Auto mode, the mode 0b used, a classifier also reviews commands. "No rule stops" is exact, in the test name and both logs.

**S3. The rollback row for 1c now breaks the suite.** It says "Remove the `ask` key", which fails 6 tests. Log the new undo: revert `689dc2b` and `d13bf2d` together.

**S4. Give Muninn's row its spread.** "Muninn agrees" holds for the mean only: its median is 0.5, and one session supplies 55 of the 70 prompts. The table's columns for sessions over 3 and maximum are Nidhogg's alone and should say so. On Muninn the shipped list had 1 session of 8 over the bar, with 5 prompts. The count runs high there: with quoted text left whole, it falls from 9 prompts to 5, with no session over 3.

**S5. Three live texts tell the older story.**
- `docs/tasks.md:36` (OVERWATCH) still lists 1e as wholly ahead. Add "the hub's half shipped 2026-12-22, three commands only".
- Release entry G (`docs/plans/20261002_overwatch_release_entries_draft.md:366`) still names the full list. Add "list to be decided again".
- `docs/design/from_template_to_project.md:276` describes `.claude/settings.json` as hook configuration only. A new repo now also inherits the ask rules and the test that pins them.

README.md, CLAUDE.md, and the rest of `docs/design/` say nothing about prompts, so nothing there is false.

**S6. The work terminal gets these rules at its next pull of the hub.** "The work release does not move" is true of downstream repos. OVERWATCH 0b, run in the hub checkout there, will find a rule already loaded, so a control run has to remove it first. Add that to the P1 task that writes the work-terminal procedure.

---

## What I Checked

| Question | Result |
|---|---|
| Can the test fail? | Yes. Dropping the key, any one rule, moving the list to `deny` or to the top level, misspelling `Bash`, narrowing a rule, adding one, or reordering: each fails 1 to 6 of 17 tests |
| "6 of its 17 cases failed before the rules existed" | True: with `87471ad`'s settings, 6 failed and 11 passed |
| Suite | `collected=798 passed=798 skipped=0`; the new file also passes with `CI=true` |
| `[gate]` lands alone | True: `d13bf2d` touches only `.claude/settings.json` |
| Log against the saved outputs | Every figure matches, including 653 − 29 = 624 and 432 of 521 |
| Scripts' logic | `ask_count.py` and `narrow.py` reach 521 by separate matchers. Both count each call once and charge subagents to their session |
| Muninn, re-run | The fifteen rules now give 77 prompts, mean 9.62, against the log's 70 and 8.75. The rise includes this review's own calls; the maximum is still 55 |
| README block | No line prompts. In 74 docs, only the two `uv cache clean` lines in the venv skill's troubleshooting page do, which is intended |
| Private terms, em dashes, `/pcc` checks 1, 3, 5, 6, 7 | 0, 0, and nothing printed |

UNVERIFIABLE by me: every Nidhogg figure, because this review ran on Muninn only. I compared them with the saved output files, not with the machine.
