# Review: CONOP ARMORY, the Plan

**Author**: code-reviewer
**Date**: 2026-12-22
**Type**: Plan review (the one round task 0a requires)
**Subject**: `docs/plans/conop_armory_template_fixes_and_pull_channel.md` at `eb56848`

## Verdict

| Wave | Verdict | What must change first |
|---|---|---|
| Wave 1 | **GO-WITH-FIXES** | 1a, 1b, 1d and 1f may proceed. 1c waits for a corrected 0c (C1). 1e and the wave's exit need a check that can fail (C2) |
| Wave 2 | **GO-WITH-FIXES** | C3 and W6 to W12 enter the Standards before 2a starts |

The approach holds. A1, A2, A4, A5, A6 and A9 ran in scratch clones (A6 with a local path in place of the GitHub URL), and A8 validated. The suite was green with A1 and A2 applied, with and without `CI=true`: 745 passed, 3 skipped. The faults are in the checks: two gates report a pass they did not earn, and 2a's rule leaves the shipped agents unable to open the skills it names.

3 Critical, 15 Warning, 8 Suggestion. The plan is approved and append-only, so each fix lands as a dated Status Log entry that amends the Standard it names.

**How this was checked.** Clones under the session scratchpad, each with its own `.venv` (Python 3.12.13, Claude Code 2.1.355). "Unfixed" is a clone at `eb56848`. "Fixed" is that clone with A1 and A2 applied. Nothing was installed into Claude Code. Quoted documentation is from code.claude.com, read 2026-12-22.

---

## Critical

### C1. The ask-rule replay counts subagent transcripts as sessions, so 0c's pass is not a measurement of A2

**Where**: Appendix A3; Status Log, "0c on Muninn"; assumption A2; task 1c.

**What**: A3 walks every `*.jsonl` under the projects directory and calls each file a session. Subagent transcripts live there too. The recorded `sessions=15` is 5 sessions plus 10 subagent transcripts. The script also counts some calls twice, because a transcript can hold the same tool call on two lines with one id.

Counting each call once and charging subagent calls to their session gives:

| Basis | Sessions | Prompts | Mean | Bar |
|---|---|---|---|---|
| 0c as recorded | 15 | 17 | 1.13 | 3 |
| Up to the plan's commit | 5 | 16 | 3.20 | 3 |
| Finished sessions only | 3 | 13 | 4.33 | 3 |

**Why it matters**: 1c rests on this gate, and the kill-criterion is "mean above 3 prompts a session". The corrected figure straddles the bar: about 2.8 when 0c ran (13 from finished sessions plus 1 in the session then open, over 5), 3.20 at the commit, 4.33 over finished sessions. Subagent prompts belong in the count: "Claude Code surfaces the prompt in your main session" ([sub-agents](https://code.claude.com/docs/en/sub-agents.md)). The sample is small, and one session holds 13 of the 16, so this says "not yet passed". It does not say "failed".

**Fix**: key each call by its id and its session, re-run here and on Nidhogg, and correct the Status Log. If the mean is above 3, the lead narrows the rules or raises the bar.

```python
session = log.parts[log.parts.index("subagents") - 1] if "subagents" in log.parts else log.stem
calls[block["id"]] = (session, command)   # count hits over calls.values(), grouped by session
```

Evidence: transcript listing → 5 top-level files, 10 finished subagent files, 3 more from today's running agents. `python3 -I dedup.py` (A3's own rules and matcher) → `finished before 2026-12-22: sessions=3 prompts=13 (from subagents 3) mean=4.33 each=[13, 0, 0]`; `all, up to the plan commit 09:09Z: sessions=5 prompts=16 (from subagents 3) mean=3.20 each=[13, 3, 0, 0, 0]`. Counts only; no command text was printed.

### C2. Task 1e's Standard and Wave 1's exit criterion both pass on the template nobody has fixed

**Where**: task 1e, Standard; Wave 1, Exit criterion; Appendix A6.

**What**: A6 replaces `myproject` in every file, the audit hook included, and deletes the notebook tests. That covers the faults 1a and 1b exist to repair. Run against the unfixed template, the block ends green and the hook logs `MISSING_TEST`. Both halves of the exit criterion are met with no Wave 1 work done.

The block also clones from GitHub, where `main` is still `71b560d`. Run "unedited" on the topic branch, it tests the old template and passes.

**Why it matters**: the wave closes, and the lead is asked to approve Wave 2, on a check that cannot fail.

**Fix**: add two checks that fail today, and say that the exit runs after the lead approves the push (or against a local path, named as such).

```bash
(cd /tmp && "$OLDPWD/.venv/bin/python" -c "import my_new_project")                 # fails without 1a
cmp .claude/hooks/post-tool-shift-left-audit.sh <hub>/.claude/hooks/post-tool-shift-left-audit.sh   # differs without 1b
```

`cmp` passes only when 1b also rewords the hook's comments, which A2 already asks for.

Evidence, unfixed template: A6 → `646 passed, 3 skipped`; hook on an untested file → `MISSING_TEST file=.../src/my_new_project/utils/untested_thing.py`; import from `/tmp` → `ModuleNotFoundError: No module named 'my_new_project'`; `cmp` → exit 1. Fixed template: A6 → `652 passed, 3 skipped`; import exit 0; `cmp` exit 0 with the comments reworded. `git ls-remote origin refs/heads/main` → `71b560d…`; local `main` → `eb56848…`.

### C3. After 2a, the shipped agents are told to use skills they cannot open

**Where**: decision D6; task 2a; `tools:` in `.claude/agents/code-reviewer.md`, `proposer.md`, `python-prototyper.md`, `test-runner.md`.

**What**: D6 says "the verifying-claims skill" resolves in both channels. For the main session it does. The four shipped agents each carry a `tools:` list, and none lists `Skill`. The docs: "To prevent a subagent from invoking skills entirely, omit `Skill` from the `tools` list" ([sub-agents](https://code.claude.com/docs/en/sub-agents.md)). Today `code-reviewer` reaches the review protocols by reading a path. 2a removes the path and leaves nothing in its place. In a plugin repo the files sit in the plugin cache, outside the project.

**Why it matters**: the reviewer would skip the prose and claims protocols without an error, in the hub and in every consumer. 2a's test passes, because the text is clean.

**Fix**: in 2a, add `Skill` to the `tools:` line of each agent whose text names a skill, and add a test: an agent file that names a skill lists `Skill`. In 2e, have `sop:code-reviewer` quote a severity rule from the prose `REVIEWING.md`.

Evidence: `sed -n '1,8p' .claude/agents/*.md` → `tools: Read, Write, Edit, Grep, Glob, Bash, WebSearch, WebFetch` (code-reviewer, proposer), `Read, Edit, Write, Bash, Grep, Glob` (python-prototyper), `Read, Bash, Grep, Glob` (test-runner).
UNVERIFIED: the failure in a live plugin session; I was told not to install a plugin.

---

## Warnings, Wave 1

### W1. The README's clearing step turns the green suite red, and its list is short

**Where**: task 1e, Standard, last sentence.

**What**: 1e proves the suite before the records are cleared and says nothing about after. With the named records cleared and the task list emptied, one test fails: `test_state_block.py` needs a numbered step in the Focus section. The long guide tells the reader to leave that section empty. `/pcc` check 5 then prints three MISSING lines. The list also omits `CHANGELOG.md`, the rows of `docs/gaps.md`, `docs/doctrine-updates.md` (160 KB), `docs/propagation-protocol.md`, and the two files 1f creates.

**Fix**: give the reader a stub task list with one Focus step, complete the list, and add to the Standard: "the suite passes and check 5 is clean after the clearing step."

Evidence: fixed template, after clearing → `TOTAL passed=651 failed=1`, `AssertionError: the Focus has no numbered step`; check 5 → `MISSING: docs/reviews/20261117_hub_case_notebook_maut_audit.md`, `MISSING: docs/reviews/20261117_hub_case_notebook_review.md`, `MISSING: tests/unit/test_notebooks.py`.

### W2. The split hides 41 open tasks from `/sitrep` and from the reference check

**Where**: task 1f, Standard.

**What**: `/pcc` check 5 scans `docs/tasks.md` down to `## Completed`. Parked items leave that range, so "check 5 clean" cannot fail on them. `/sitrep` reads `docs/tasks.md` for the defects under KNOWN ISSUES; a P3 defect disappears from the report. The Standard updates only `/task` and `/session-end`.

**Fix**: name the parked file in `/sitrep`'s sources. Extend check 5 to `docs/tasks-parked.md`, test first, as its own `[gate]` commit, because `pcc.md` is a gate surface.

Evidence: simulated split → `docs/tasks.md` 55,656 bytes with 45 open, `tasks-parked.md` 41 open. A nonexistent path written into a parked item → check 5 prints nothing. The parked file holds 30 distinct paths. No test reads the moved sections: whole suite after the split → `TOTAL passed=739 failed=0 skipped=3`.

### W3. The ask rules miss spellings that OVERWATCH 1e names, and the note admits only two gaps

**Where**: Appendix A4 and its introduction.

**What**: OVERWATCH 1e covers "`rm` with recursive flags", `git add -u`, `git commit -a`, and `git clean`. These forms of the same commands run without a prompt: `rm -f -r x`, `rm -vrf x`, `rm x -rf`, `/bin/rm -rf x`, `sudo rm -rf x`, `git -C sub clean -fdx`, `git -C sub add -A`, `git add --update`, `git add ./`, `git commit -qam m`, `git commit -m m -a`. So do two close neighbours, `mc rb --force` and `uv cache prune`. A4's note mentions only `find -delete` and a Python `rmtree`.

**Why it matters**: a reader will take "recursive `rm` prompts" as covered. The practical risk is low: none of the 13 broad or recursive commands in this machine's finished sessions slipped through.

**Fix**: add `Bash(rm -f -r*)`, `Bash(git add --update*)`, `Bash(git commit -qa*)`, `Bash(git -C * clean*)`, and `Bash(git -C * add -A*)`. The fourth also prompts on a `git -C` commit whose message holds the word "clean". Put the remaining forms in A4's note and in the pinning test as known gaps.

Evidence: A3's matcher over 15 intended and 23 variant spellings → `should prompt, does: 15 of 15`; all 23 variants pass. The docs agree on the shape: `Bash(rm *)` doesn't stop `/bin/rm -rf build/`, and `Bash(git push *)` doesn't stop `git -C . push` ([permissions](https://code.claude.com/docs/en/permissions.md)). What A4 gets right, from the same page: a matching ask rule beats a broader allow, reaches inside compound commands and past `timeout` and leading variable assignments, and still prompts in auto mode and in `bypassPermissions`.

### W4. Task 0b has no control, so another prompt could be read as the rule working

**Where**: task 0b, Condition.

**What**: the probe is `cd /tmp && git clean -n`. The docs list a second reason for that shape to prompt: "`cd` with `git`: prompts when the `cd` changes into a different directory". Auto mode also drops the blanket `Bash` allow. A prompt alone does not show which rule raised it.

**Fix**: run the same command once without the rule and record "no prompt", then once with it and record "prompt", with the mode each time.

UNVERIFIED: whether the control prompts here; that needs an interactive session.

### W5. A6 says an agent gets one prompt, at `git add .`; three of its lines match

**Where**: Appendix A6, introduction.

**What**: `rm -rf .git` and `rm -r notebooks …` match `Bash(rm -r*)`. An agent that runs the block line by line gets three prompts. In a non-interactive run, a call that needs approval is denied, so the block stops at its third line.

**Fix**: "Once 1c lands, three lines prompt: `rm -rf .git`, `rm -r notebooks …`, and `git add .`."

Evidence: A3's matcher over A6 → `rm -rf .git ['rm -r*']`, `rm -r notebooks … ['rm -r*']`, `git add . ['git add .']`.

---

## Warnings, Wave 2

### W6. The plugin tells consumers to follow a skill it does not ship

**Where**: D2 against D5; task 2a's test; Appendix A8 and A9.

**What**: D2 leaves the display skill out. The kernel hook still sends "All data displays follow the designing-clear-data-displays skill", and `code-reviewer.md` line 41 sends figure reviews to that skill's `REVIEWING.md`. 2a's test looks for path strings, so it passes.

**Fix**: ship the display skill, or drop the Figure kernel and that checklist line from the plugin. Then add the missing test: every skill named in shipped text or hook output is in A8's list.

Evidence: `git grep designing-clear-data-displays` over the core → `code-reviewer.md:41`, `writing-simple-and-direct/SKILL.md:11`; A9's output, line 19 → `All data displays follow the designing-clear-data-displays skill.`

### W7. 2a's test bans 17 of the 22 references it is meant to clear, and misses the one the hook prints

**Where**: task 2a, Standard.

**What**: F11's 22 references include `.claude/hooks/` and `.claude/README.md`. The test bans three prefixes, which match 17. The audit hook ships too. Its warning text, which reaches the consumer's agent on every miss, says `See .claude/skills/shift-left-testing/VERTICAL-SLICING.md`. 2a's gate note covers `pcc.md` and `pci.md`, not the hook.

**Fix**: say that "ships" includes both hook scripts, ban `.claude/hooks/` and `.claude/README.md` outside an allowlist, and name the hook among 2a's `[gate]` edits.

Evidence: `git grep -ohE` over the core → `(skills|commands|agents)`: 17 in 7 files; adding `hooks|README`: 22 in 8 files. Hook lines 6 and 110 hold the path.

### W8. The kernels reach the main session and not the agents

**Where**: D5; Appendix A8, `SessionStart`.

**What**: in the hub, a subagent loads `CLAUDE.md` and so gets all four kernels. The documented list of what a subagent starts with has no entry for session-start hook output; `SubagentStart` is the separate event that can "inject context into the subagent". A plugin repo's `code-reviewer` would write its report without the prose or claims kernel, and 2e asks only the main session.

**Fix**: register the script under `SubagentStart` as well, with the event name read from the hook's input. Add a 2e check: `sop:code-reviewer` states Claim Style rule 4.

Evidence: [sub-agents](https://code.claude.com/docs/en/sub-agents.md), "What loads at startup"; [hooks](https://code.claude.com/docs/en/hooks.md), SubagentStart.
UNVERIFIED: in a live plugin session.

### W9. The seed carries the hub's machine roster and exclusion list, and 2c's Standard does not notice

**Where**: Appendix A10, Root and Known work; task 2c, Standard.

**What**: `config/project.yaml` is on the seed list. It holds four machine entries with reference paths, and the hub's list of repos that propagation skips. A10's known work does not mention it. "No hub history, reviews, or tasks travel" is still true, so the Standard passes.

**Fix**: seed the file with the `unknown` machine only and no `propagation:` block, and test for both.

Evidence: seed built from A10's 27 files → `machines=4 exclude= 2`. With both removed the suite is unchanged: `2 failed, 92 passed`, the two `test_gaps.py` failures A10 already lists.

### W10. The seed lacks files the shipped commands and agents read

**Where**: Appendix A10; assumption A3's kill-criterion.

**What**: `code-reviewer` reviews against `docs/design/pillars.md`, and `/session-start` points to it and to `docs/design/roadmap.md`. Neither is seeded. Nor are `docs/sessions/`, which Step 3 lists, and `docs/reviews/`, where the reviewer writes. A3 fails if "`/sop:session-start` stops on a missing path", so 2e could fail for a cause 2c should have caught.

**Fix**: seed a short `pillars.md` and the empty directories. Test that every `docs/`, `config/`, or `scripts/` path named in shipped text exists in the seed or sits on an allowlist with a reason.

Evidence: core paths that exist in the hub and not in the seed → 8, among them `docs/design/pillars.md (3 files)`, `docs/design/roadmap.md (2 files)`, `docs/doctrine-updates.md (2 files)`.

### W11. 2e's kernel question passes without the plugin if the seed keeps the hub's `CLAUDE.md`

**Where**: task 2e; task 2c; Appendix A10.

**What**: 2e asks the model to state Claim Style rule 4. A10 records that the prototype copied `CLAUDE.md` whole, and a whole copy holds all four kernels. 2c's Standard does not require them gone. The model would then answer from `CLAUDE.md`, and A3 would pass with a dead hook.

**Fix**: 2c's test asserts that the seed's `CLAUDE.md` has none of the four kernel headings. 2e adds a control: with the plugin disabled, the model cannot state the rule.

Evidence: seed built from A10 → `grep -cE '^## (Prose|Figure|Claim|Picture) Style$' CLAUDE.md` → `4`.

### W12. `claude plugin validate .` passes on a path that does not exist

**Where**: task 2b, Standard; MOP 3.

**What**: the validator lists each component path as `pathsNotRead`. It does not open the skills, commands, or agents of a marketplace entry. Broken frontmatter also passes.

**Fix**: keep the command as a JSON check and let the tests carry the rest: each listed skill directory holds a `SKILL.md` whose frontmatter parses, and each agent and command file parses. The new hook script is a gate surface, so it needs its own `[gate]` commit; 2b does not say so.

Evidence: A8 as written → `✔ Validation passed`, exit 0. With `shift-left-testing` renamed to `shift-left-testingX` in the file → `✔ Validation passed`, exit 0. With unparseable frontmatter in `test-runner.md` → the same.

---

## Warnings, Measures and Lifecycle

### W13. The pilot's rollback does not bring the copies back

**Where**: Rollback table, last row.

**What**: `scripts/adopt_doctrine.py` copies the Level 0 skills, one command, and the hook. It installs no agents, five commands stay missing, and the kernels do not return to `CLAUDE.md`. The row also does not say to uninstall the plugin, so a repo that follows it runs both channels, which the plan lists as an enemy force. Wave 4's "remove the marketplace file" would strand the pilot the same way.

**Fix**: order it: uninstall the plugin, copy `.claude/` from the tag, restore the kernels, and only then delete the marketplace file.

Evidence: run against an empty scratch repo → exit 0; `.claude/commands` holds `session-end.md` only; `.claude/agents` → `No such file or directory`.

### W14. MOE 1, 2, and 4 can each pass without the outcome they name

**Where**: Measures of Success; Waves 3 and 4; assumption A4.

- **MOE 1** compares unlike things. The baseline counts files edited in place. A plugin consumer cannot edit a plugin file (F10), so its count is low by construction. An empty override log reads as zero overrides, and 30 days with two sessions still counts. **Fix**: count by command (files in the pilot's `.claude/{skills,commands,agents,hooks}` plus logged workarounds), require a line per session, "none" included, and set a floor of sessions.
- **MOE 2** says one command. A8 gives two: `marketplace update`, then `plugin update`. The 27 seeded files, among them the four formats and `tests/isolation.py`, get no update from either. **Fix**: "two commands, plus the seeded files by hand", and list those files.
- **MOE 4** names the Claim Style kernel, but the without-arm drops the whole plugin: four kernels, nine skills, and the hooks. Its verdict would remove a kernel on evidence about all of them. "Above zero" is also inside the noise: with five cases at three runs an arm and no true effect, the difference still comes out positive about 4 times in 10. **Fix**: compare two builds, with and without the kernel, and set the margin before the run. `decision-scientist` can size it.

Evidence: [plugin evals](https://code.claude.com/docs/en/plugin-evals.md): "a case's runs are repeated without it", and the default is three runs. Exact binomial, 15 runs an arm: P(difference > 0) = 0.42, 0.43, 0.42, 0.38 at true pass rates of 0.3, 0.5, 0.7, 0.9.

### W15. The freeze has no end date, and no kill-criterion has an owner

**Where**: O4; Assumptions; Waves 3 and 4.

**What**: the freeze ends when Wave 4 closes. Wave 4 needs 30 days of pilot, and the pilot starts when the lead names a repo. If no repo is named, the hub stays frozen. `.claude/commands/task.md` line 47 requires a named owner for every exit and kill-criterion, because "an ownerless criterion defers itself indefinitely".

**Fix**: name an owner for each criterion, and a calendar date on which the lead re-rules on the freeze if Wave 3 has not started.

Evidence: `grep -ci owner` on the plan → `1`, the marketplace file's `"owner"` key.

---

## Suggestions

- **S1 (1a). The worktree guard covers pytest only.** In a worktree on the shared `.venv` with every module broken, the suite failed as it should (13 collection errors), while `python -m myproject.utils.machine` printed the main checkout's answer. Before A1, that command ran the worktree's code. Tell worktree users to set `PYTHONPATH=src` or build their own `.venv`.
- **S2 (1b). The new match reaches any `src/` in the repo.** Editing `tests/fixtures/demo/src/pkg/widget.py` now logs `MISSING_TEST`; the old glob ignored it. The hub has no such file today. Skip paths under `tests/`, or match `src/?*` at the root and accept that monorepos lose the audit.
- **S3 (1d). The flag stops the command, not the push.** The docs confirm that it works on command files. The model can still commit and push through Bash, so write the Purpose as "the lead decides when `/session-end` runs". Nothing in the agents, teams, or skills relies on the model running it. The command's description also leaves the model's context, and the model may call it only when the user's message holds `/session-end` as a separate word.
- **S4 (1b, 1c). Split the commits.** `/pcc` check 6 WARNs when a gate surface is staged with a test. The hub's last hook change put them in two commits (`c5f1c96`, `1c3212d`). Say so in both Conditions.
- **S5 (2b). Say where "draft" is read from.** No skill has a machine-readable status. `SKILLS_FRAMEWORK.md`, "Level 0 Drafts", is the one list a test can parse. List the six commands by file too: D1 promises explicit lists, and A8 ships the whole directory, so a new hub command would reach consumers unreviewed.
- **S6 (2b). Pin the kernel headings by name in the test.** Changing `## Claim Style` to `## Claim style` drops that kernel from A9's output with exit 0. A test that reuses the hook's own pattern would agree with it.
- **S7 (2b, 1e). The copy channel will inherit the marketplace.** After Wave 2, a repo started from the README block carries `.claude-plugin/` and offers a second marketplace named `tacsop`. Add it to A6's `rm -r` line.
- **S8 (MOE 3). Name the command behind "about 40,000".** The four files `/session-start` always reads, the newest session doc, and `CLAUDE.md` come to about 39,800 tokens at 4 bytes each, and about 25,600 after the split. The target is reachable; the measure needs its file list.

**Prose**: four passes per `REVIEWING.md`. No finding: the point comes first, and there are no em dashes or listed cruft words.

---

## Facts Re-Run

| Fact | Result here |
|---|---|
| F1 | Holds: 739 passed, 3 skipped. The recorded 737 and 5 differ by two skips |
| F2 | Holds: `ModuleNotFoundError` from outside the repo |
| F3 | First half holds: 7 collection errors. The "1 failed, 736 passed" run was not repeated |
| F4 | Holds: exit 0, no output, no log |
| F5 | Holds: no `ask` key, empty `deny`, `acceptEdits` |
| F6 | Holds: `d03e66a` is an ancestor of HEAD; the doctrine log mentions `tests/isolation.py` once, inside another entry |
| F8 | Holds: 159,909 and 18,368 bytes, 742 lines, 91 tests |
| F9 | UNVERIFIED by me, as instructed. A9 printed 4,452 characters, four sections |
| F10 | `CLAUDE.md` not loaded: confirmed in the docs. The rest was not checked |
| F11 | Holds: 22 references in 8 files, 16 `myproject` lines in 6 |
| F12 | Bytes, 12 commits, and 85 tasks hold. "175 since October 1" is the count since September 30; from October 1 it is 169 |
| F13, F14 | Hold: 28,128 tokens for the task list; 213 lines, 64 of them kernels |
| F15 | The docs confirm that evals load no `CLAUDE.md` |
| F16 | Holds: no file under `.claude/` sets the flag |

## Not Checked

- F7: one of its two consumers is not public, and no wave rests on the exact counts.
- Anything that needs a live session or an installed plugin: F9, 0b, 2e, and the live halves of C3 and W8.
- Windows, and the work terminal.
- `scripts/new_repo.py`, which does not exist yet. I built the seed by hand from A10's list.
- The branch in progress, `topic/armory-layout`. I read its commit subject and nothing else.
