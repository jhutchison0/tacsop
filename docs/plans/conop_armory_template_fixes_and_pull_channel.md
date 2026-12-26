# CONOP ARMORY: Fix the Template, Then Let Repos Draw From It

**Status**: Approved (2026-12-22; append-only from this point, changes land in the Status Log)
**Date**: 2026-12-21
**Lead**: John Hutchison. Session lead: the agent that picks this up.
**Parent task**: the P1 line in `docs/tasks.md`, added by task 0a.
**Evidence base**: a review of `71b560d` on 2026-12-21, run in scratch copies on Linux with Python 3.12.13, uv, and Claude Code 2.1.354. Nothing was pushed or written to any repo. A figure marked (est.) is an estimate.

---

## Start Here

For the agent that executes this. The sections Facts, Findings, and Recommendations sit ahead of the usual CONOP order because the lead asked for them first.

1. Run `git log --oneline 71b560d..HEAD`. If a commit there touched a file a fact names, re-run that fact's check before you rely on it.
2. The lead approved this CONOP on 2026-12-22, so 1a, 1b, 1d, 1e, and 1f may run. Task 1c runs last in Wave 1, on the results of 0b and 0c. Wave 2 waits for a check-in with the lead after Wave 1. The lead has already ruled on O1 to O5; do not ask again. O6, the pilot's name, comes from the lead directly before Wave 3.
3. Tasks 1a, 1b, 1c, and 1e each get their own `topic/armory-<slug>` branch and one logical change. Tasks 1d and 1f land on `main`. Pushing `main` needs the lead's word each time.
4. Appendix A holds content that already ran. Still write the test first: copy the test, watch it fail, then apply the change.
5. This repo is public. Name no private repo in a commit, review, or session doc from this work. The pilot repo's name stays out of this file.

**Stop and report** when any of these happens:
- A falsifier meets its kill-criterion.
- The suite is red after a merge.
- A step would write into a downstream repo.
- `/pcc` check 7 prints a line. Its WARN counts: it means the machine has no private-term list and the check did not run.

---

## Problem

A repo started from this template today does not work until someone repairs it by hand. The README's steps end with seven test files that cannot import. The audit hook stops working the moment the package is renamed, and prints nothing to say so.

After bootstrap, each consumer holds its own copy of about 80 workflow files. The copies drift from the hub in both directions. The hub answers with more delivery machinery, and most of its recent growth is prose whose effect nobody has measured. A new repo is about to start, so the lead asked whether to rebuild tacsop first.

**Answer**: no rebuild. Fix the template, publish the core so a repo can draw it instead of copying it, and prove that on the one new repo.

---

## Facts

Each was measured on 2026-12-21 at `71b560d` unless it says otherwise.

### The template

**F1. The hub's suite passes.** 737 passed, 5 skipped, in about a minute.
Check: `.venv/bin/pytest -q -rs`. Three skips need pandas; two need a non-root user.

**F2. The package imports only as `src.myproject`.** `import myproject` raises `ModuleNotFoundError`, yet `docs/design/from_template_to_project.md` lines 348 and 623 tell the reader to write `from myproject...`. The cause is `where = ["."]` with `include = ["src*"]` in `pyproject.toml`, plus `src/__init__.py`.
Check: from outside the repo, `<repo>/.venv/bin/python -c "import myproject"`.

**F3. The README's new-repo steps end red.** The rename comment lists `pyproject.toml`, `config/project.yaml`, `CLAUDE.md`, and `tests/`, and leaves out `src/`. Followed as written, seven test files fail at collection. With every occurrence renamed, one test still fails (1 failed, 736 passed): a case notebook cites hub commit `acdab6e`, which a new history does not hold.
Check: run README "Line of Effort 1" in an empty directory.

**F4. The audit hook goes silent after a rename.** Its glob is `*/src/myproject/*.py`. Fed a file under any other package, it exits 0 and writes no output and no log line.
Check: Appendix A2's first test.

**F5. No rule asks before an irreversible command.** `.claude/settings.json` allows `Bash` without a pattern, has no `ask` key, has an empty `deny`, and sets `acceptEdits`. The template hands the same file to every new repo.

**F6. The ask rules are approved and held.** CONOP OVERWATCH task 1e (approved 2026-09-30, target 2026-10-16) waits on tasks 0b and 0d, and both run on the work terminal. These rules would not have caught the 138 GB deletion in that CONOP: a test fixture did it, and an ask rule sees only the command text. The fix for that shape is `tests/isolation.py`, merged 2026-10-01 (`d03e66a`) and still absent from `docs/doctrine-updates.md` as an entry.

### The delivery channel

**F7. Copies drift.** Two consumers were compared with the hub across 83 shared files: the 78 under `.claude/`, four format docs, and `tests/isolation.py`. Each file was matched by git blob hash against every version the hub has ever had.

| Consumer | Same as hub | Older hub version | Edited locally | Absent |
|---|---|---|---|---|
| Newest (bootstrapped 2026-11-09) | 51 | 0 | 14 | 18 |
| `paperboy` (public) | 22 | 24 | 23 | 14 |

Five of the newest consumer's 14 edits change only the package name. The oldest file `paperboy` holds dates from 2026-05-19.

**F8. Pushing costs this much today.** `docs/doctrine-updates.md` is 159,909 bytes across 20 entries. `propagate_doctrine.py` and `adopt_doctrine.py` total 742 lines, held by 91 test functions. The protocol is 18,368 bytes. Open gaps G3, G11, and G15 exist because one machine can never list the whole fleet.

**F9. The existing tree already works as a plugin.** One marketplace file, with no file moved, was served from a local git server and installed with the real CLI. All of this was observed:

| Checked | Result |
|---|---|
| Contents | 9 skills, 6 commands, 4 agents, 2 hooks; unlisted skills stay out |
| Standing cost | about 1,050 tokens a session for names and descriptions (est., by `claude plugin details`), plus about 1,100 for the kernels (est.) |
| Update | `claude plugin update` moved the install to the new commit |
| Rollback | adding the marketplace at a tag installed the older commit |
| Isolation | installed at project scope, it reads `disabled` in a second repo |
| House-style kernels | the session-start hook put all four in the transcript, about 4,450 characters |

**F10. A plugin cannot carry everything.** `CLAUDE.md` in a plugin is not loaded, and the manifest has no field for permission rules. One skill inside a marketplace plugin cannot be turned off by itself. A project skill with the same name loads beside the plugin's skill and does not replace it. Every name gains a prefix, so `/pcc` becomes `/sop:pcc`.

**F11. Shipped files point at paths a plugin consumer will not have.** The core's commands, agents, and skills hold 22 references to `.claude/...` paths across 8 files, and 16 lines across 6 files name `myproject`.

### The hub

**F12. The hub more than doubled in twelve weeks, mostly in prose.** Tracked bytes went from 1,749,690 on 2026-09-30 to 4,050,207. Of 175 non-merge commits since October 1, 12 touched `src/myproject/`. `docs/tasks.md` holds 85 open tasks: 13 P1, 31 P2, 41 P3. Two CONOPs are approved and unfinished, one is in debate, and one is shelved.

**F13. `/session-start` reads about 40,000 tokens (est., 4 characters a token).** `docs/tasks.md` is about 28,000 of them. Its Completed section and its P3 items are half of that file.

**F14. `CLAUDE.md` is 213 lines.** Claude Code's memory page says to stay under 200. The four style kernels take 64 lines.

**F15. Nobody has measured whether a kernel changes what the model does.** Gap G5 says so for Claim Style, and its test waits on work-terminal transcripts. `claude plugin eval` now runs the same prompts with and without a plugin. It loads no `CLAUDE.md`, so it can test a kernel only if the plugin delivers that kernel.

**F16. The model may run `/session-end` by itself.** `LANGUAGE.md` defines a command as run "only when the user types" it. Claude Code lets the model invoke command files unless their frontmatter says `disable-model-invocation: true`. No file under `.claude/` sets it, and `/session-end` commits and pushes.

---

## Findings

**N1. The template fails at its main job, and the repairs are small.** (F2, F3, F4.) High. All three share one cause: the package name is written into files that should not need it. The prototype fixed the layout in 23 files with the suite green.

**N2. The guard on irreversible commands is held at home for a reason that exists only at work.** (F5, F6.) High. Whether a prompt appears depends on the machine's permission mode, and home machines can answer that for themselves today.

**N3. Copying cannot keep 25 consumers current.** (F7, F8.) High. Two consumers show it from both ends: the newest changed 14 of its 65 held files, and the older one is behind on 24. More push machinery treats the symptom.

**N4. The October rejection of plugins was half right.** (F9, F10.) Medium. `docs/reviews/20261022_anthropic_docs_feed_proposer.md` line 144 rejected them because an install gives no per-item choice. That still holds inside one plugin. It matters less than the review assumed, because the newest consumer's edits are mostly names, paths, and examples that shared files should not contain.

**N5. The hub grows by adding rules, and no rule has shown an effect.** (F12, F15.) Medium. This is a statement about missing evidence. The rules may work. Nobody can say which.

**N6. Every session pays for history it does not use.** (F13, F14.) Medium. Two moves of existing text cut the task list by half.

**N7. One command with side effects is not user-only, and the glossary says it is.** (F16.) Medium. The fix is three lines.

**N8. The content is sound.** (F1.) The suite, the test-first discipline, the isolation tripwire, the escalation ladder, and the planning formats all stand. A rebuild would spend its time recreating them.

---

## Recommendations

| ID | Recommendation | From | Task | Who decides |
|---|---|---|---|---|
| R1 | Make the package import by its own name | N1 | 1a | Agent |
| R2 | Make the audit hook name no package | N1 | 1b | Agent, gate review |
| R3 | Ship the ask rules here now; keep the work release held | N2 | 0b, 0c, 1c | Lead: yes (O1) |
| R4 | Mark `/session-end` user-only | N7 | 1d | Agent |
| R5 | Make the README's new-repo block end green | N1 | 1e | Agent |
| R6 | Split the task list so a session reads half as much | N6 | 1f | Agent |
| R7 | Publish the core as one plugin, from the files where they are | N3, N4 | 2a to 2e | Lead: yes (O2, O3) |
| R8 | Start one new repo on the plugin and count its local overrides for 30 days | N3, N4 | Wave 3 | Lead (O6) |
| R9 | Measure one kernel, then keep or cut by the result | N5 | Wave 4 | Lead |
| R10 | Add no skill and no CONOP to the hub until Wave 4 closes | N5 | 0a | Lead: yes (O4) |

If only three get done, do R1, R2, and R5. They cost the least, and every later repo gains from them whatever happens to the plugin.

---

## Situation

### Friendly Forces (what we have)

- A green suite with pins on commands, skills, hooks, and gaps, so a broken reference usually fails a test.
- `tests/unit/test_shift_left_hook.py`, which already drives the hook with JSON on stdin inside a throwaway repo. Task 1b extends it.
- OVERWATCH task 1e, which has already settled that the gate is an ask and which commands it covers.
- `.claude/skills/verifying-claims/EXAMPLES.md`: seven before-and-after pairs, ready to calibrate Wave 4's grader.
- Working prototypes of tasks 1a, 1b, 1d, 1f, 2b, and 2c. Appendix B says what they did not show.

### Enemy Forces (what works against us)

- **Two channels in one repo.** A repo that holds copies and also installs the plugin loads both. Only a repo seeded without copies may install it.
- **Every hub commit is a new plugin version**, a session doc included. Updates run only when someone asks for them, because background updates are off by default for this kind of marketplace.
- **The whole repo travels.** An install copies all 4 MB, reviews included. The repo is public, so this exposes nothing new.
- **`jq` is a silent dependency.** Both hooks exit 0 without it and do nothing.
- **Scope pull.** The hub has 85 open tasks, and this CONOP touches files many of them name. The freeze (O4) is the guard.

### Terrain (the ground we operate on)

- `.claude/hooks/`, `.claude/settings.json`, and the `pcc` and `pci` commands are gate surfaces. A change to one lands alone, tagged `[gate]` (WHETSTONE D4).
- OVERWATCH is approved and append-only. O1 changes it through a dated Status Log entry.
- Existing consumers own their copies. Nothing here changes a file in any of them.
- Windows is untested here. The hooks are bash, and the lead's Windows machines run them through Git Bash or WSL.

### Assumptions

| Assumption | Cheapest falsifier | Blast radius if wrong | Kill-criterion |
|---|---|---|---|
| A1. An ask rule prompts on the home machine in its usual permission mode, despite the blanket `Bash` allow | Task 0b, one live command | Task 1c | No prompt: 1c stops, and OVERWATCH's hook option returns to the lead |
| A2. The ask rules prompt rarely enough to live with | Task 0c, the replay in Appendix A3 | Task 1c | Mean above 3 prompts a session (OVERWATCH A4's bar): narrow the rules first |
| A3. A live session uses the plugin's skills, commands, and kernels | Task 2e, one session in a scratch repo | Waves 3 and 4 | The model cannot state a kernel rule without opening a file, or `/sop:session-start` stops on a missing path |
| A4. A repo can live on shared files without editing them | Wave 3's override count | Wave 4's verdict on R7 | More than 3 core files overridden in 30 days |
| A5. `claude plugin eval` fires the plugin's session-start hook | Wave 4's first case: ask for a kernel rule | R9 | The with-plugin arm cannot state it: test the skill alone and leave G5 open |

---

## Mission

The hub lead, with the existing roster, repairs the template and publishes its core as one plugin by the start of the next new repo, in order to let a repo stay current by drawing from the hub instead of maintaining its own copy.

---

## Approaches Considered

### Approach A: Fix the template, keep pushing copies
Do Wave 1 and stop. Lowest risk, and worth doing alone. It leaves F7 and F8 as they are, and the new repo becomes the 26th copy. **Risk**: low.

### Approach B: Rebuild tacsop from scratch
Clears the prose and the drift in one motion. It also discards 613 test functions and nine months of recorded decisions, delays the new repo, and leaves 25 consumers pointing at a hub that no longer matches them. The defects found are small and local. **Risk**: high.

### Approach C: Fix the template, then test the plugin on one new repo
Wave 1 stands by itself. The plugin reads the files where they already live, so a failed pilot costs one marketplace file and one hook. **Risk**: low to medium.

### Approach D: Move every consumer to the plugin in one cycle (bold alternative)
Ends the drift soonest and retires the push scripts at once. It bets 25 repos on a channel no live session has used, and several consumers sit on machines this hub cannot see. **Risk**: high.

**Recommendation**: Approach C. It contains A, so the work of Wave 1 is never wasted. It reaches D's outcome only if the pilot earns it.

---

## Design Decisions

D1 to D7 were locked by the lead's approval on 2026-12-22. O1 to O5 are ruled.

- **D1. The plugin reads the existing tree.** One entry in `.claude-plugin/marketplace.json` with `"source": "./"` and explicit lists. No skill, command, or agent moves, so the copy channel, the links, and the pins keep working.
- **D2. One plugin, not several.** It carries the workflow core. The display, notebook, lake, venv, and config skills stay out. Each can become its own entry later if a repo asks for it.
- **D3. No `version` field.** The commit is the version. The pilot tracks `main` and moves when someone runs the update. A tag, `sop-pilot-1`, marks the point to return to.
- **D4. Project scope only.** Installed for the whole machine, the plugin would load beside the copies in every existing consumer.
- **D5. The kernels travel by session-start hook.** The hook prints four sections of the hub's own `CLAUDE.md`, so no new copy exists. At about 4,450 characters it fits the 10,000-character limit.
- **D6. Shared files name skills, not paths.** "The verifying-claims skill" resolves in both channels. `.claude/skills/verifying-claims/SKILL.md` resolves in one.
- **D7. No doctrine entry before Wave 4.** Consumers should not adopt a channel that may be withdrawn. The ask rules keep their place in OVERWATCH's release.

### Ruled by the lead, 2026-12-21

| ID | Question | Ruling | What it releases |
|---|---|---|---|
| O1 | Split OVERWATCH 1e: ship the ask rules in the hub after a home-machine check, and keep the work release behind 0b and 0d? | Yes | 1c, once this CONOP's 0b and 0c report |
| O2 | Open a pull channel beside the push channel, reversing the October review? | Yes, for one pilot | Wave 2 |
| O3 | Plugin name, which prefixes every command | `sop`; `/pcc` becomes `/sop:pcc` for a repo on the plugin | 2b |
| O4 | Freeze new skills and new CONOPs in the hub until Wave 4 closes? | Yes | The freeze starts at 0a |
| O5 | Add `uv cache clean` to the ask rules? | Yes | 1c |

**What the freeze covers**: no new skill directory and no new CONOP in the hub. Drafts stay drafts, and a review already owed on one may finish. Fixes to existing skills go on as before.

**What O3 does not change**: in the hub, and in every repo that holds copies, the command stays `/pcc`. No file is renamed.

### Open

| ID | Question | Recommended | Waits on it |
|---|---|---|---|
| O6 | Which repo is the pilot? The lead tells the session lead directly; it is not written here | The next new personal repo | Wave 3 |

---

## Measures of Success

**MOP (did we do it right)**
- The suite is green after every merge, with and without `CI=true`.
- The README block, run in an empty directory, ends green.
- A test fails if the marketplace file lists a path that does not exist, or ships a draft skill.
- One `code-reviewer` pass per gate change, findings addressed.

**MOE (did it work)**

| Measure | Today | Target | Measurable |
|---|---|---|---|
| MOE 1. Core files a new repo overrides | 14 of 65 held, on the newest consumer's first day | 3 or fewer (a judgment, not a measurement) | 30 days after the pilot's first session |
| MOE 2. Steps to bring a repo current | One hand-applied entry at a time | One command | At the pilot's first update |
| MOE 3. Tokens `/session-start` reads at the hub (est.) | About 40,000 | 27,000 or fewer | When 1f merges |
| MOE 4. What the Claim Style kernel adds, with the plugin against without | Unknown (G5) | Above zero | Wave 4 |

**Calibration**: MOE 4's grader must first pass all seven After texts and fail all seven Before texts in `verifying-claims/EXAMPLES.md`. Until it does, its scores decide nothing.

---

## Wave Breakdown

Waves 0 to 2 are detailed. Waves 3 and 4 stay at sketch level until A3 passes.

### Wave 0: Decide and Falsify

- **Team**: the lead and the session lead. No branch.

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 0a. Review, approve, register | The lead's approval opens Wave 1 | This file at `docs/plans/conop_armory_template_fixes_and_pull_channel.md` | One `code-reviewer` round on this file, findings addressed. The lead approves; Status reads Approved, with the date in the Status Log. Appendix A7's line is in `docs/tasks.md`. The Focus section names this CONOP first and states the freeze |
| 0b. See an ask rule prompt | The lead learns whether R3 works on this machine | Home machine, usual permission mode. Add `"ask": ["Bash(git clean*)"]` under `permissions` in `.claude/settings.local.json`, restart, and have the agent run `cd /tmp && git clean -n` | Prompt seen or not seen, with the mode and the Claude Code version, in the Status Log. That one rule is removed afterward. Add and remove only that key: the file may hold the machine's own settings |
| 0c. Count past prompts | The lead learns what R3 costs in interruptions | Appendix A3 on the home machine's transcripts | The script's `sessions= prompts= mean= max=` line and per-rule counts are in the Status Log. No command text is recorded |

- **Exit criterion**: the CONOP is Approved, and A1 and A2 have results. The other Wave 1 tasks need not wait for A1 and A2.

### Wave 1: Fix the Template

- **Team**: `bug-fix` (`python-prototyper`, `test-runner`), with `code-reviewer` on 1a, 1b, and 1c. Who writes which path is under Agent and Team Design.
- **Order**: 1a, then 1b, then 1e, because each edits text the next one relies on. 1d and 1f are independent. 1c goes last, because its rules prompt on commands the other tasks run (`rm -rf`, `git add .`).

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 1a. Import by name | Anyone writing code in a new repo; settles how every later repo imports | `topic/armory-layout`; Appendix A1 | `tests/unit/test_package_layout.py` fails first, then passes. `git grep -n 'src\.myproject' -- src scripts notebooks .claude` prints nothing. Suite green with and without `CI=true` (prototype: 739 passed, 5 skipped). In a worktree that uses the main checkout's `.venv`, the suite tests the worktree's code. The commit message tells each other machine to reinstall after it pulls: `uv pip install --python .venv -e ".[dev]"` |
| 1b. Hook names no package | New repos keep the audit after a rename | `topic/armory-hook`, after 1a; Appendix A2; lands alone as `[gate]` | The renamed-package test fails first, then passes. A checkout under a folder named `src` logs nothing for its `scripts/`. `git ls-files -s` shows mode 100755 on the hook. Suite green (prototype: 741 passed, 5 skipped) |
| 1c. Ask rules | The lead gets a prompt before an irreversible command | `topic/armory-ask`, after O1, O5, 0b, and 0c; Appendix A4; lands alone as `[gate]` | `.claude/settings.json` holds the rules, and a new test pins the list. One live prompt observed. OVERWATCH's Status Log carries Appendix A11's entry, with the work release still held. The open P2 task on `uv cache clean` in `docs/tasks.md` is closed |
| 1d. `/session-end` is user-only | The lead decides when a session commits and pushes | On `main`; Appendix A5 | Frontmatter present. `LANGUAGE.md`'s **Command** entry says the flag is what makes a command user-only. `/pcc` stays callable by the model, because `/session-end` Step 2 tells the agent to run it |
| 1e. README block ends green | The next person who starts a repo | `topic/armory-bootstrap`, after 1a and 1b; Appendix A6 | The block runs unedited in an empty directory and the suite passes (prototype: 648 passed, 5 skipped). The long guide's Steps 1 to 4 point to it and no longer use pip, or delete the two plan formats. The README says which hub records to clear after the block: `docs/sessions/`, `docs/reviews/`, `docs/plans/` except the two formats, and the items in `docs/tasks.md` |
| 1f. Split the task list | Every hub session reads less | On `main`. Move Completed to `docs/tasks-completed.md` and open P3 items to `docs/tasks-parked.md`, word for word | `wc -c docs/tasks.md` is under 60,000. Open items across the files still total 85 plus any added since. `/task` and `/session-end` Step 4 name both new files. Suite and `/pcc` check 5 clean |

- **Exit criterion**: from a fresh clone of `main`, the README block ends with a green suite, and editing an untested file under the renamed package writes a `MISSING_TEST` line. Then stop: the lead and the session lead check in before Wave 2 starts.

### Wave 2: Publish the Core as a Plugin

- **Team**: `feature-development` without `proposer`; the approach is settled here.
- **Order**: 2a, 2b, 2c, 2d, 2e.

| Task | Purpose | Condition | Standard |
|---|---|---|---|
| 2a. Name skills, not paths | Makes shared files true in both channels | `topic/armory-names`. The 22 references and 16 `myproject` lines in F11. `/session-start` Step 1.5 needs the package name when it runs: read `paths.source` in `config/project.yaml` | A new test fails first: no file the plugin ships contains `.claude/skills/`, `.claude/commands/`, `.claude/agents/`, or `myproject`. `/pcc` checks may keep the paths they scan. Edits to `pcc.md` and `pci.md` land as their own `[gate]` commit |
| 2b. Marketplace file and kernel hook | A repo can install the core | `topic/armory-plugin`; Appendix A8 and A9 | Tests pin four things: every listed path exists; no draft skill is listed; the hook's output equals the four `CLAUDE.md` sections; that output is under 10,000 characters. `claude plugin validate .` passes |
| 2c. Seed script | Replaces the hand bootstrap for plugin consumers | `scripts/new_repo.py`, test-first; Appendix A10 | One command writes a new repo from a file list, with no `.claude/skills`, `commands`, `agents`, or `hooks`. Its suite passes. Its `.claude/settings.json` registers the marketplace and enables the plugin at project scope. No hub history, reviews, or tasks travel |
| 2d. Gate | The lead learns whether to publish | One `code-reviewer` pass over 2a to 2c | GO, or GO-WITH-FIXES with every fix applied and the reviewer's probes re-run |
| 2e. Publish and see it live | Settles A3 | The lead says push. Tag `sop-pilot-1`. A scratch repo made with 2c | In one live session: the model states Claim Style rule 4 without opening a file; `/sop:session-start` reaches Step 5; writing an untested file under `src/` logs `MISSING_TEST`. All three outputs are in the session doc |

- **Exit criterion**: A3 has passed from the published repo, not a local path.

### Wave 3: Pilot (sketch)

Seed the pilot with 2c. Work in it normally for 30 days. Log each time a shared file had to be overridden: which file, why, and whether the hub could have avoided it. Fix hub causes in the hub.
**Exit criterion**: 30 days since the first session, with the override log in hand.

### Wave 4: Measure and Decide (sketch)

Write five eval cases for the Claim Style kernel, each a task where a false "done" is easy. Calibrate the grader, then run `claude plugin eval`. Five cases cost about 30 agent runs plus judge calls, charged to the lead's plan, so ask first. Then the lead rules:

- **MOE 1 met**: write the ADR for the pull channel. Offer it to each existing consumer the next time that repo is opened. Push only what a plugin cannot carry.
- **MOE 1 missed**: remove the marketplace file and the kernel hook. Wave 1 stands.
- **MOE 4 at or below zero**: take that kernel out of the standing context and keep its skill.

**Exit criterion**: a dated ruling on R7 and R9, and a terminal status on this CONOP.

---

## Rollback

| Change | Undo |
|---|---|
| 1a, 1b, 1d, 1e | Revert the merge commit. No consumer received it |
| 1c | Remove the `ask` key |
| 1f | Move the text back; nothing was rewritten |
| Wave 2 | Delete `.claude-plugin/` and the kernel hook. 2a's wording may stay |
| The pilot | Add the marketplace at `#sop-pilot-1`, or run `scripts/adopt_doctrine.py` to go back to copies |

---

## What We Do NOT Build

- A rebuild, or a second doctrine repo.
- New skills, agents, or team templates.
- A move of `.claude/skills/` or any other directory.
- Migration of the 25 existing consumers.
- Scheduled or automatic updates. The lead ruled out scheduled checks on 2026-11-02 (CONOP PICKET).
- A `PreToolUse` guard, unless A1 fails.
- Better push machinery. `propagate_doctrine.py` stays as it is until Wave 4.

---

## Agent and Team Design

None new; uses the existing roster. Reviewers write only their report and scratch files.

`python-prototyper` never modifies `.claude/`, and tasks 1a to 1d, 2a, and 2b all do. The lead ruled on 2026-12-22 that the session lead makes those edits and the agent's rule stays as it is.

| Role | Writes |
|---|---|
| Session lead | `.claude/`, `pyproject.toml`, `README.md`, `notebooks/`, docs, commits, merges |
| `python-prototyper` | `tests/` first, then `src/` and `scripts/` |
| `test-runner` | Nothing; confirms red, then green |
| `code-reviewer` | Its report, on this file (0a), 1a, 1b, 1c, and the 2d gate |

---

## References

- `docs/plans/conop_overwatch_claim_verification_and_irreversible_guards.md`: tasks 0b, 0d, 1e; decision D3; assumptions A3 and A4
- `docs/plans/conop_whetstone_recursive_doctrine_loop.md`: D4, gate surfaces land alone
- `docs/reviews/20261022_anthropic_docs_feed_proposer.md`: the October plugin decision
- `docs/gaps.md`: G3, G5, G11, G15
- `docs/tasks.md`: the open items on the template guide, the `CLAUDE.md` length, and `uv cache clean`
- Claude Code docs, read 2026-12-21: [plugin manifest](https://code.claude.com/docs/en/plugins-reference), [hosting a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace.md), [plugin evals](https://code.claude.com/docs/en/plugin-evals.md), [permissions](https://code.claude.com/docs/en/permissions.md), [hooks](https://code.claude.com/docs/en/hooks.md), [skills](https://code.claude.com/docs/en/skills.md), [memory](https://code.claude.com/docs/en/memory.md)

---

## Status Log

- **2026-12-21**: Drafted from a review of `71b560d`. No debate round yet.
- **2026-12-21, the lead's rulings**, given in the drafting conversation. O1 yes, O2 yes, O4 yes ("yes to all three"). O3 `sop` and O5 `uv cache clean`, each called "solid". The session lead read the O3 answer as accepting the plugin's name and its command prefix, not as renaming `/pcc`. O6 stays open. Approval of the CONOP itself is still owed at 0a.
- **2026-12-22, amended before approval**, from a rehearsal of A1, A2, and A6 in a scratch clone on Muninn (Claude Code 2.1.355, uv 0.12.1). As drafted, all three ended green: hub 743 passed and 3 skipped, with and without `CI=true`; new repo 650 passed and 3 skipped. The rehearsal found two failures that no test showed. (1) After 1a, pytest in a worktree on the shared `.venv` imported the main checkout's code: a module broken on purpose in the worktree still passed its 9 tests. `pythonpath = [".", "src"]` fixes it, and A1 gains a test. (2) After 1b, a checkout under a folder named `src` logged 2 false `MISSING_TEST` lines. Matching the path inside the repository fixes it, and A2 gains a test. With both fixes the suite gave 743 passed and 3 skipped. Also amended: 1c goes last, `code-reviewer` joins 1a, the session lead writes `.claude/`, 1e names the records to clear, and other machines reinstall after 1a.
- **2026-12-22, 0c on Muninn**: `sessions=15 prompts=17 mean=1.13 max=10`; by rule, `rm -r*` 9, `git add -u*` 8, `git add -A*` 1. The mean is under A2's bar of 3. The sample is small and includes the session that ran the count; Nidhogg holds the larger set.
- **2026-12-22, approved** by the lead, with these amendments and a check-in after Wave 1. The approval came before 0a's `code-reviewer` round. The round still runs, and its findings land here as dated entries.
- **2026-12-22, 0a's review returned** (`docs/reviews/20261222_armory_plan_review.md`): GO-WITH-FIXES for Wave 1 and for Wave 2, with 3 Critical, 15 Warning, and 8 Suggestion findings. Finding IDs below are the review's. Each finding is accepted, and its Fix paragraph amends the task it names, except the four listed for the lead.
- **2026-12-22, correction to the 0c entry above** (C1): A3 counted each subagent transcript as a session and some calls twice, so its mean of 1.13 is wrong. Recounted with each call keyed by its id and charged to its top-level session: 13 prompts over 4 finished sessions, mean 3.25, maximum 13. That is over A2's bar of 3, on a sample too small to settle it. 1c stops here until the lead rules. Any further replay uses the corrected count.
- **2026-12-22, Wave 1 amended.** 0b: run `echo probe && git clean -n` once with the rule and once without it, because `cd` before `git` can prompt for its own reason (W4). 1c: A4 gains the five patterns W3 lists, and the forms still missed go in its note and in the pinning test. 1e and the wave's exit: the new package imports from outside its repo, and its hook is byte-identical to the hub's, since the old check passed on the unfixed template (C2). The block runs against a local path until the lead approves a push. After the records are cleared, the suite passes and `/pcc` check 5 is clean (W1). 1f: `/sitrep` reads the parked file, and check 5 scans it, in a `[gate]` commit of its own (W2). A gate change and its tests go in two commits (S4).
- **2026-12-22, Wave 2 amended.** 2a: each agent that names a skill lists `Skill` in `tools:` (C3), and the test covers the hooks and all 22 references (W7). 2b: tests parse every listed file, because `claude plugin validate` passes on a path that does not exist (W12), and pin the kernel headings by name (S6). The kernels also go out at `SubagentStart` (W8). 2c: the seed drops the hub's machine roster, exclusion list, and kernels, and gains the files the shipped commands read (W9, W10, W11). 2e: the kernel question also runs with the plugin off (W11). Rollback: uninstall the plugin, copy `.claude/` from the tag, restore the kernels, then delete the marketplace file (W13).
- **2026-12-22, owed by the lead at the Wave 1 check-in.** (1) 1c: narrow the rules, raise the bar, or count on Nidhogg first (C1). (2) Ship the display skill in the plugin, or drop the Figure kernel from it (W6). (3) Reword MOE 1, 2, and 4 so that each can fail (W14). (4) Name an owner for each kill-criterion, and a date on which the freeze is ruled on again if Wave 3 has not started (W15).
- **2026-12-22, 0b passed; A1 holds.** On Muninn, in Auto mode, the lead ran `echo probe && git clean -n` in two new VS Code sessions (extension 2.1.355 is the newest installed). With `"ask": ["Bash(git clean*)"]` in `.claude/settings.local.json`, Claude Code asked first. With the rule removed, the command ran without asking. The rule is gone from the machine. 1c still waits on A2.
- **2026-12-22, 1a merged** (`1cd4cdc`), reviewed GO-WITH-FIXES (`docs/reviews/20261222_armory_1a_layout_review.md`), every finding applied. Rollback for 1a also needs the reinstall. 1d landed as `efbc8a4`.
- **2026-12-22, 1e amended again**, from 1b's review: its Standard also covers the four passages in `docs/design/from_template_to_project.md` that tell the reader to edit the hook's path (the file-table row, Step 6, section 4, and the pitfall).
- **2026-12-22, Wave 1 is done except 1c.** 1b merged as `5933614`, 1f as `e8e04f7`, 1e as `c4b8278`, each reviewed by `code-reviewer`. The exit criterion holds on a fresh clone of local `main`: the README block gives 673 passed and 3 skipped, the package imports from outside its repo, its hook is byte-identical to the hub's, and an untested file logs `MISSING_TEST`. The block clones GitHub, so it works for a reader only once `main` is pushed. 1e's review found that a failed clone ran the block in the reader's own folder; four tests now hold the fix. MOE 3: the files `/session-start` always reads (`CLAUDE.md`, `config/project.yaml`, the task list, the gap register, the command itself, and the newest session doc) come to 101,365 bytes, about 25,300 tokens (est.), under the target of 27,000. Wave 2 waits for the check-in.
- **2026-12-22, the Wave 1 check-in: the lead's four rulings.** (1) 1c: count on Nidhogg first, which is the next entry. (2) W6: the display skill ships in the plugin, so D2's list of skills that stay out loses "display" and A8's list gains `designing-clear-data-displays`. (3) W14: MOE 1, 2, and 4 are reworded; the wording below replaces the table's. (4) W15: the lead owns every kill-criterion and exit ruling, the session lead owns the measurements behind them, and the lead rules on the freeze again on 2027-01-31 if Wave 3 has not started.
  - **MOE 1**: files in the pilot's `.claude/{skills,commands,agents,hooks}` plus logged workarounds. Every pilot session writes a line in the override log, "none" included. Target 3 or fewer, read 30 days after the first session and only with at least 10 sessions logged.
  - **MOE 2**: two commands, `claude plugin marketplace update tacsop` and then `claude plugin update sop@tacsop --scope project`, plus the seeded files by hand. 2c lists those files.
  - **MOE 4**: two builds of the plugin, with and without the Claim Style section and alike in everything else. The passing margin is set before the run.
- **2026-12-22, 0c on Nidhogg: A2 is false for the fifteen rules, and 1c is narrowed.** Hub sessions only, because the rules live in the hub's settings: 29 sessions, 521 prompts, mean 17.97, median 3, maximum 226, and 14 sessions over the bar of 3. Muninn agrees on the mean and not on the median: 8 sessions, mean 8.75, median 0.5, maximum 55. The kill-criterion says to narrow the rules first. A3 as corrected would have hidden this: over every project on Nidhogg it reports a mean of 1.55, because 624 sessions of other projects dilute the hub's 29. Any later count is per repo.

  | What would prompt | Nidhogg mean | Nidhogg sessions over 3 | Nidhogg maximum | Muninn mean |
  |---|---|---|---|---|
  | The fifteen rules of A4 | 17.97 | 14 of 29 | 226 | 8.75 |
  | Recursive `rm` outside temp folders, broad `git add` and `git commit -a`, and the last row (est.) | 9.86 | 10 of 29 | 125 | 5.25 |
  | Recursive `rm` outside temp folders, and the last row (est.) | 2.97 | 5 of 29 | 52 | 2.62 |
  | `git clean`, `mc rm`, `uv cache clean` | 0.17 | 0 of 29 | 2 | 0.88 |

  The rows marked (est.) infer a target from the command's text, and an ask rule cannot exempt a folder, so either would need a `PreToolUse` hook, and one that follows shell variables: see the review entry below. Subagents raised 432 of the 521. Evidence: three scripts on standard input to `ssh nidhogg 'python3 -I -'`, which printed counts and wrote nothing, and the same three on Muninn. "A3, per repo" in Appendix A holds one script that replaces them.
- **2026-12-22, 1c ships the last row, on the lead's word.** Four rules, because `git -C <dir> clean` is a spelling of the first (W3) and raises the mean only to 0.21. `tests/unit/test_permission_rules.py` pins the list and records ten commands no rule stops, recursive `rm` and `git add -A` among them. A6's introduction and W5 no longer apply: no line of the README block prompts. Whether recursive `rm` gets a hook is OVERWATCH's question now, filed in `docs/tasks.md`.
- **2026-12-22, 1c reviewed**: GO-WITH-FIXES, 0 Critical, 5 Warning, 6 Suggestion (`docs/reviews/20261222_armory_1c_ask_rules_review.md`). Applied: W3 to W5 and the Suggestions. **W5 changes what a hook would cost.** The third row's 2.97 needs a hook that follows a variable set earlier in the same command. One that reads literal paths comes to 10.59 on Nidhogg and 6.50 on Muninn, over the bar on both. **W1 is not applied**: `Bash(git -C * clean*)` also stops a `git -C` commit whose message holds " clean". The narrower rule the review offers would let `git -C sub clean build -f` through, and loosening a permission rule is the lead's call. The test records the false alarm. **W2 is owed**: 0b saw only `git clean*` prompt, from local settings. After the merge, in a new session, `git -C . clean -n`, `uv cache clean --help` and `mc rm --help` should each ask. The undo for 1c is now to revert its `[gate]` and `[test]` commits together, because the test fails without the `ask` key.
  Evidence: "A3, per repo" → Nidhogg `all fifteen rules sessions=29 prompts=522 mean=18.00 over3=14 max=226`, `rm outside temp, lost ... mean=3.00`, `the same, variables not traced ... mean=10.59 over3=11 max=96`, `lost: the rules shipped ... prompts=6 mean=0.21 over3=0 max=2`; Muninn `variables not traced ... mean=6.50`, `the rules shipped ... mean=1.38 over3=2 max=5`, higher than the table because today's sessions wrote and tested these very commands.
- **2026-12-22, W2 closed for two of the three commands: the rules ask, live.** On Muninn the lead had Claude run `git -C . clean -n` and `uv cache clean --help`, and Claude Code asked before each. With 0b's `git clean`, three of the four rules have now been seen to ask; the lead did not note the permission mode. `Bash(mc rm*)` is tested against the model only, because `mc` is not installed on Muninn. 1c's Standard is met.
  Evidence: the lead's report in the session, 2026-12-22.
- **2026-12-22, Wave 2 built: 2a, 2b and 2c, on one branch.** 2b came before 2a, because 2a's test reads the marketplace file to know what ships. The plugin lists ten skills, six commands, four agents and two hook scripts where they already are. `scripts/new_repo.py` writes a 35-file repo, and `--list` prints the files a plugin update never touches (MOE 2). A8 and A9 are superseded by the files in the tree: A9 as printed names the wrong event to a subagent. The README's new-repo block now drops the plugin files (S7). The suite caught one defect before the gate: `core.fileMode` is off on Muninn, so git had recorded the kernel hook as mode 644 and no install could have run it.
- **2026-12-22, 2d: GO-WITH-FIXES**, 1 Critical, 6 Warning, 8 Suggestion (`docs/reviews/20261222_armory_wave2_gate.md`). **C1**: a seeded repo never got the plugin, because `enabledPlugins` turns a plugin on and does not install it. The printed steps and the seed's two orientation files now give both install commands. W2 to W6 and the Suggestions are applied, except S8's `/pcc` half, which is filed in `docs/tasks-parked.md`. **W1 waits for the lead**: a skill's sidecar files sit outside the project, so reading one asks first and a `-p` run refuses it. The review's fix seeds a standing read permission for the plugin's own cache, and a permission in every new repo is the lead's call.
  Evidence: a repo seeded from `4b4efd4` and set up by its printed steps alone, with an isolated config directory, a local stand-in for GitHub and a stub for the model → `95 passed, 2 skipped`; `Successfully installed plugin: sop@tacsop (scope: project)`; both update commands succeed; `git status --porcelain` prints nothing; the session's request holds the kernels and every `sop:` name but `sop:session-end`, which only the user may start. Eight faults planted one at a time, the review's six among them → each fails one test.
- **2026-12-22, 2e waits for the lead.** Pushing `main` publishes the plugin, because the repo is public. 2e then runs in a live session from the seed's printed steps, and adds one check from the gate: `sop:code-reviewer` quotes a severity rule from the prose skill's `REVIEWING.md`.
- **2026-12-22, the lead approved the push and W1's read permission.** Every seeded repo now allows `Read(~/.claude/plugins/cache/tacsop/sop/**)`, one rule, for the plugin's own folder. `python-prototyper` built it test-first and `code-reviewer` probed it: GO-WITH-FIXES, 0 Critical, 2 Warning, 3 Suggestion, all applied. The gate's own wording, `cache/tacsop/**`, also covered any plugin this marketplace ships later, and no plugin update can narrow a seeded repo's settings, so the rule names `sop`. Claude Code ignores the rule until someone trusts the clone, and a `-p` run never offers to, so the printed steps and the seed's `CLAUDE.md` and `README.md` now say to run `claude` once and accept. The rule matters in manual mode, which is the default for `-p`, and in `acceptEdits`; in auto mode the read passes without it. It misses when `CLAUDE_CONFIG_DIR` moves the cache.
  Evidence: Claude Code 2.1.355 in a throwaway home with a stub for the model → without the rule, the main session and `sop:code-reviewer` are each refused the prose skill's `REVIEWING.md`; with it, both read it; in manual and `acceptEdits` modes, reads elsewhere under `~/.claude`, `..` paths, symlinks that point out, and every write tried in the cache stay refused. Writes in auto mode are UNVERIFIED: a classifier decides them, and the stub is not one. Fifteen faults planted one at a time → each fails a test.
- **2026-12-22, 2e: published, and seen live; A3 holds.** `main` and the tag `sop-pilot-1` went to GitHub at `7ee3927`. The lead then installed the plugin from GitHub in a repo seeded by 2c and ran one interactive session on Muninn (Claude Code 2.1.355). Every check passed. Wave 2's exit criterion is met; the outputs 2e's Standard asks for are in `docs/sessions/20261222_armory_the_sop_plugin_goes_public.md`.

  | Check | Result |
  |---|---|
  | Claim Style rule 4, no file opened | Quoted word for word, from the session-start hook's text |
  | The same question with the plugin off | "no "Claim Style" rules are in my context"; with it back on, quoted again |
  | `/sop:session-start` | Reached the Step 5 summary |
  | An untested file under `src/` | `MISSING_TEST file=.../src/sop_live_check/greeting.py expected=tests/**/test_greeting.py` |
  | `sop:code-reviewer` quotes the prose skill's `REVIEWING.md` | "**Critical**: never issued for style", from the plugin's copy |

  Three notes. (1) The lead had to allow each `/sop:session-start` command. The session lead's own instructions had started the session in manual mode, and all five commands were issued before the switch to auto took hold: they waited 5 to 24 seconds, and those issued after it 0.1 to 2.2. The seed does not carry the hub's blanket `Bash` allow, so a manual session in a seeded repo asks for each command. (2) That session read the review file in auto mode, which needs no rule, so W1's rule was checked apart: `claude -p` in manual mode with a real model quoted `REVIEWING.md:30`, and with the rule removed the read was refused. (3) The lead's claude.ai account also supplies a `writing-simple-and-direct` skill, with older text and none of the files it points to. In a repo on the plugin, the plain skill name then opens neither copy, and the kernels use the plain name: `Unknown skill: writing-simple-and-direct. Several skills match that name`, 3 of 3 runs. With the account's copy turned off for the repo, the plain name opens the plugin's, 2 of 2. In the hub the project's own copy wins. The seed also has no file for the override log MOE 1 is read from. Both are filed in `docs/tasks.md`.
  Evidence: the lead's report, checked against the session's transcript and the scratch repo's audit log; the plugin-off and plugin-on answers from `claude -p` with the reading tools denied.

- **2026-12-23, the lead changes Wave 3: the pilot is every repo on one machine, tonight.** The lead's words set the end state: less distribution machinery through the plugin, this hub as the doctrinal framework, and each repo's task list split as this one is. The four rulings (F1 to F4), the design, and the undo are in `docs/plans/opord_armory_fleet_migration.md`. What they change here: D2 gains `python-venv-management` and `configuration-management`; D4's "only a repo seeded without copies" and the entry in "What We Do NOT Build" on existing consumers no longer hold for that machine's repos; D7's wait ends for them. OVERWATCH's hold on Claim Style and `verifying-claims` is lifted for the plugin, with the delivery date in each repo's merge commit. The ask rules (task 1c's work half) keep their hold: the ruling did not name them. D3, D5, D6 and the freeze (O4) stand.
  Evidence: the lead's answers in the session of 2026-12-23. Reviewed the same night by `proposer` (`docs/plans/20261223_fleet_migration_proposal.md`) and twice by `code-reviewer` (`docs/reviews/20261223_outgoing_updates_review.md`, `docs/reviews/20261223_fleet_migration_order_review.md`).

- **2026-12-24, Wave 3 as changed: fifteen repos are on the plugin, and eight are not, each for a stated reason.** The hub was pushed at `158e55d`. One repo went first and was used live before a second changed: the model quoted Claim Style rule 4 from the plugin, `/sop:session-start` reached Step 5 and applied that repo's own notes, and `sop:proposer` read its old memory under the new name. The other fourteen followed. Of the eight, three hold a finished branch their owner must land, two had their finishing work stopped by the model's safeguards, one has a large uncommitted change, one has no commit yet, and one is a stale second clone. MOE 1 now reads per repo, from each merge date; the first reading is due on or after 2027-01-23. The dated entries this hub used to push are closed, `scripts/adopt_doctrine.py` is gone, and D7's "no doctrine entry before Wave 4" has nothing left to hold.
  Evidence: `jq -r '.plugins["sop@tacsop"][].projectPath'` over the install record → 15 paths; each repo's suite before and after, run without a network → no test got worse in the 14 whose suite this machine can run; `docs/sessions/20261223_the_fleet_takes_the_plugin.md`.

- **2026-12-25, the lead changes D3 and D4: one install per machine, following `stable`.** The lead's words, 2026-12-24: "the goal is a single install per machine, not per repo, ideally following a singular stable branch". D3 becomes: the commit is still the version, and machines follow `stable`, a pointer that moves to a commit on `main` only on the lead's word. D4 becomes: installed at user scope and turned off there, so it loads only where a repo's settings turn it on; D4's reason, that it would load beside the copies in other repos, still holds and is met. The install updates itself. `scripts/setup_machine.sh` sets a machine up and adds the ask rules of task 1c to the user's own settings, so they hold in every repo; that releases the work half of 1c for a machine where the script runs. Reviewed by `proposer` and by two `code-reviewer` runs; the gate was GO-WITH-FIXES, 1 Critical, 9 Warning (`docs/reviews/20261225_armory_stable_gate.md`). `proposer` would have kept a marketplace entry in each repo, naming `stable`, so that an unset machine warns by itself. Declined: it puts the channel's address in every repo, and the warning tells the reader to make a per-repo install.
  Evidence: `git ls-remote origin` → `stable` and `main` at `21f1a02`; the install record on this machine → one line, `user 21f1a0238350`; a session in each of the fifteen repos → one copy of the house style, and none in a folder that does not turn the plugin on.

---

## Appendix A: Content That Ran

### A1. Package layout (task 1a)

The test, first. Save as `tests/unit/test_package_layout.py`:

```python
"""The package imports by its own name once installed, never through `src`."""

import subprocess
import sys
from pathlib import Path


def _import(name: str, cwd) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", f"import {name}"], cwd=cwd, capture_output=True, text=True)


def test_the_package_imports_by_its_own_name(tmp_path):
    result = _import("myproject", tmp_path)
    assert result.returncode == 0, result.stderr


def test_src_is_not_a_package(tmp_path):
    assert _import("src.myproject", tmp_path).returncode != 0


def test_the_suite_tests_the_checkout_it_runs_in():
    # A worktree that shares the main checkout's .venv would otherwise import the main checkout's code.
    import myproject

    assert Path(myproject.__file__).is_relative_to(Path(__file__).resolve().parents[2])
```

The third test fails only in a worktree that uses another checkout's `.venv`. See it fail there before you add `src` to `pythonpath`.

Then the change. `test_shift_left_hook.py` keeps its `src.` line on purpose: it proves the hook still reads that import form in older consumers.

```bash
git rm -q src/__init__.py
sed -i 's/^where = \["\."\]/where = ["src"]/; /^include = \["src\*"\]/d' pyproject.toml
sed -i 's/^pythonpath = \["\."\]/pythonpath = [".", "src"]/' pyproject.toml
git grep -l 'src\.myproject' -- src tests scripts notebooks .claude \
  | grep -vE 'test_shift_left_hook|test_package_layout' \
  | xargs sed -i 's/src\.myproject/myproject/g'
rm -rf ./*.egg-info
uv pip install --python .venv -e ".[dev]"
.venv/bin/pytest -q
```

### A2. Audit hook (task 1b)

Append to `tests/unit/test_shift_left_hook.py`:

```python
# The hook names no package. A repo cloned from the template renames its package on
# day one, and a glob that still says `myproject` audits nothing and says nothing.


def test_a_renamed_package_is_audited_without_editing_the_hook(tmp_path):
    repo = _repo(tmp_path)
    (repo / "src" / "myproject").rename(repo / "src" / "renamed")
    log = _run_hook(repo, repo / "src" / "renamed" / "widgets.py")
    assert "MISSING_TEST" in log


def test_a_file_directly_under_src_is_not_audited(tmp_path):
    repo = _repo(tmp_path)
    (repo / "src" / "setup_helper.py").write_text("x = 1\n")
    assert _run_hook(repo, repo / "src" / "setup_helper.py") == ""


def test_a_checkout_under_a_folder_named_src_is_not_a_source_tree(tmp_path):
    parent = tmp_path / "src"
    parent.mkdir()
    repo = _repo(parent)
    (repo / "scripts").mkdir()
    (repo / "scripts" / "deploy.py").write_text("x = 1\n")
    assert _run_hook(repo, repo / "scripts" / "deploy.py") == ""
```

The first fails today. The second already passes and holds the boundary. The third passes today and fails once the glob is widened, until the second change below. The first change is one line. Then reword the comments that name the package:

```bash
sed -i 's#^\( *\)\*/src/myproject/\*\.py) ;;#\1*/src/*/*.py) ;;#' .claude/hooks/post-tool-shift-left-audit.sh
```

The second change goes directly after the block that exits when `project_root` is empty:

```bash
# Match inside the repository only: a checkout under ~/src/ is not a source tree.
prefix=$(cd "$(dirname "$file_path")" 2>/dev/null && git rev-parse --show-prefix 2>/dev/null)
case "/$prefix" in
    */src/?*) ;;
    *) exit 0 ;;
esac
```

### A3. Ask-rule replay (task 0c)

Run from the scratchpad and do not commit it. It prints counts only. It splits commands on shell operators, which is close to Claude Code's own matching and not identical.

```python
"""Count how often candidate ask rules would have prompted, per session. Counts only."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

RULES = ["rm -r*", "rm -R*", "rm -fr*", "rm -fR*", "rm --recursive*", "git add -A*", "git add --all*",
         "git add .", "git add . *", "git add -u*", "git commit -a*", "git commit --all*", "git clean*",
         "mc rm*", "uv cache clean*"]


def matches(rule, part):
    pattern = ".*".join(re.escape(piece) for piece in rule.split("*"))
    return re.fullmatch(pattern, part, re.S) is not None


root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".claude" / "projects"
per_rule, prompts = Counter(), []
for log in root.rglob("*.jsonl"):
    count = commands = 0
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            content = json.loads(line).get("message", {}).get("content", [])
        except (json.JSONDecodeError, AttributeError):
            continue
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("name") != "Bash":
                continue
            commands += 1
            command = block.get("input", {}).get("command", "")
            parts = [p.strip() for p in re.split(r"&&|\|\||\|&|[;|&\n()]", command)]
            hit = {rule for rule in RULES for part in parts if matches(rule, part)}
            per_rule.update(hit)
            count += bool(hit)
    if commands:
        prompts.append(count)
mean = sum(prompts) / max(len(prompts), 1)
print(f"sessions={len(prompts)} prompts={sum(prompts)} mean={mean:.2f} max={max(prompts, default=0)}")
for rule, total in per_rule.most_common():
    print(f"{total:6d}  {rule}")
```

### A3, corrected 2026-12-22. Ask-rule replay (task 0c)

Use this in place of the script above. It charges a subagent's calls to the session that started it and counts each call once. It prints counts only, and still counts a command quoted inside a heredoc, so it runs high.

```python
"""Prompts per session that the candidate ask rules would have raised. Counts only."""
import json
import re
from collections import Counter
from pathlib import Path

RULES = ["rm -r*", "rm -R*", "rm -fr*", "rm -fR*", "rm --recursive*", "git add -A*", "git add --all*",
         "git add .", "git add . *", "git add -u*", "git commit -a*", "git commit --all*", "git clean*",
         "mc rm*", "uv cache clean*"]
PATTERNS = {rule: re.compile(".*".join(map(re.escape, rule.split("*"))), re.S) for rule in RULES}

root = Path.home() / ".claude" / "projects"
seen, prompts, per_rule = set(), Counter(), Counter()
for log in root.rglob("*.jsonl"):
    project, top = log.relative_to(root).parts[:2]
    session = f"{project}/{top.removesuffix('.jsonl')}"
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            content = json.loads(line).get("message", {}).get("content", [])
        except (json.JSONDecodeError, AttributeError):
            continue
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("name") != "Bash" or block.get("id") in seen:
                continue
            seen.add(block.get("id"))
            parts = [p.strip() for p in re.split(r"&&|\|\||\|&|[;|&\n()]", block.get("input", {}).get("command", ""))]
            hits = {rule for rule in RULES if any(PATTERNS[rule].fullmatch(part) for part in parts)}
            per_rule.update(hits)
            prompts[session] += bool(hits)
counts = sorted(prompts.values())
print(f"sessions={len(counts)} prompts={sum(counts)} mean={sum(counts) / max(len(counts), 1):.2f} "
      f"median={counts[len(counts) // 2] if counts else 0} max={max(counts, default=0)}")
for rule, total in per_rule.most_common():
    print(f"{total:6d}  {rule}")
```

### A3, per repo, 2026-12-22. Replaces both scripts above for any later count

The rules live in one repo's settings, so the count covers one repo: pass a pattern for its folder name under `~/.claude/projects`, or none for the hub. It drops heredoc bodies, and it still splits inside quotes, so it runs a little high. It prints counts only.

```python
"""Prompts per session in ONE repo, for four candidate guards. Counts only; writes nothing."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = re.compile(sys.argv[1] if len(sys.argv) > 1 else r"github-(tacsop|utils)(-|$)")
HEREDOC = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*)\n.*?^\t*\3[ \t]*$", re.S | re.M)
SPLIT = re.compile(r"&&|\|\||\|&|[;|&\n()]")
KINDS = {"lost": re.compile(r"git (-C .* )?clean|mc rm|uv cache clean"),
         "stage": re.compile(r"git add (-A|--all|-u|\.$|\. )|git commit (-a|--all)"),
         "rm": re.compile(r"rm (-[rR]|-f[rR]|--recursive)")}
TEMP = re.compile(r"^(/tmp/|/var/tmp/|/dev/shm/)|scratchpad|mktemp|\$\{?(TMPDIR|TMP|SCRATCH)", re.I)
CACHE = re.compile(r"(^|/)(__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache|node_modules|\.hypothesis)(/|$)")


def kinds(command, trace):
    text = HEREDOC.sub(r"\1", command)
    temp = set()
    if trace:  # follow D=$(mktemp -d), then E=$D/x
        temp = {m[1] for m in re.finditer(r"\b(\w+)=[\"']?(\$\(mktemp|[^\s;&|]+)", text) if TEMP.search(m[2])}
        for _ in range(3):
            temp |= {m[1] for m in re.finditer(r"\b(\w+)=[\"']?\$\{?(\w+)", text) if m[2] in temp}

    def is_temp(arg):
        name = re.match(r"\$\{?(\w+)", arg)
        return ".." not in arg and bool(TEMP.search(arg) or (name and name[1] in temp))

    found, in_temp = set(), False
    for part in (p.strip() for p in SPLIT.split(text)):
        if part.startswith("cd "):
            in_temp = is_temp(part[3:].strip().strip("\"'"))
        found |= {kind for kind, pattern in KINDS.items() if pattern.match(part)}
        if KINDS["rm"].match(part):
            args = [a.strip("'\"") for a in part.split()[1:] if not a.startswith("-") and not re.match(r"\d*[<>]", a)]
            if not args or not all(is_temp(a) or (".." not in a and (CACHE.search(a) or (in_temp and a[0] not in "/~$"))) for a in args if a):
                found.add("rm outside temp")
    return found


root, seen, sessions = Path.home() / ".claude" / "projects", set(), {}
for log in root.rglob("*.jsonl"):
    project, top = log.relative_to(root).parts[:2]
    if not REPO.search(project):
        continue
    for line in log.open(encoding="utf-8", errors="replace"):
        try:
            content = json.loads(line).get("message", {}).get("content", []) if '"Bash"' in line else []
        except (json.JSONDecodeError, AttributeError):
            continue
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("name") == "Bash" and block.get("id") not in seen:
                seen.add(block.get("id"))
                command = block.get("input", {}).get("command", "") or ""
                sessions.setdefault((project, top.removesuffix(".jsonl")), []).append((kinds(command, True), kinds(command, False)))
GUARDS = {"all fifteen rules": ({"lost", "stage", "rm"}, 0), "rm outside temp, stage, lost": ({"lost", "stage", "rm outside temp"}, 0),
          "rm outside temp, lost": ({"lost", "rm outside temp"}, 0), "the same, variables not traced": ({"lost", "rm outside temp"}, 1),
          "lost: the rules shipped": ({"lost"}, 0)}
for name, (wanted, column) in GUARDS.items():
    counts = sorted(sum(bool(call[column] & wanted) for call in calls) for calls in sessions.values())
    print(f"{name:32s} sessions={len(counts)} prompts={sum(counts)} mean={sum(counts) / max(len(counts), 1):.2f} "
          f"over3={sum(c > 3 for c in counts)} max={max(counts, default=0)}")
```

### A4. Ask rules (task 1c)

These cover the commands OVERWATCH 1e names, plus `uv cache clean` (O5). Add under `permissions` in `.claude/settings.json`. An ask rule wins over the blanket allow. It matches the usual spelling of a command and is not a security boundary: `find -delete` and a Python `rmtree` pass through.

```json
"ask": [
  "Bash(rm -r*)", "Bash(rm -R*)", "Bash(rm -fr*)", "Bash(rm -fR*)", "Bash(rm --recursive*)",
  "Bash(git add -A*)", "Bash(git add --all*)", "Bash(git add .)", "Bash(git add . *)", "Bash(git add -u*)",
  "Bash(git commit -a*)", "Bash(git commit --all*)", "Bash(git clean*)",
  "Bash(mc rm*)", "Bash(uv cache clean*)"
]
```

### A5. `/session-end` frontmatter (task 1d)

First lines of `.claude/commands/session-end.md`:

```yaml
---
description: Close the session with checks, commit, push, task list, session doc
disable-model-invocation: true
---
```

### A6. New-repo block (task 1e)

Runs after 1a and 1b. It removes the notebooks because their tests check hub commits that a new history does not hold. Once 1c lands, an agent running this gets one prompt, at `git add .`; that is the rule working.

```bash
NEW=my_new_project     # a valid Python identifier
git clone https://github.com/jhutchison0/tacsop "$NEW" && cd "$NEW"
rm -rf .git
mv src/myproject "src/$NEW"
rm -r notebooks tests/unit/test_notebooks.py tests/unit/test_case_notebooks.py \
  tests/unit/test_notebook_module_port.py tests/unit/test_case_notebook_module_port.py
grep -rl myproject . | xargs sed -i "s/myproject/$NEW/g"
git init -q . && git add . && git commit -qm "[infra] Start from the tacsop template"
uv venv --managed-python --python 3.12
uv pip install --python .venv -e ".[dev]"
.venv/bin/pytest -q
```

### A7. Task line (task 0a)

```markdown
- [ ] [P1] CONOP ARMORY (`docs/plans/conop_armory_template_fixes_and_pull_channel.md`): fix the template's import name, audit hook, and new-repo steps; ship the ask rules here; publish the core as one plugin and pilot it on one new repo. Done when that CONOP carries a terminal status.
```

### A8. Marketplace file (task 2b)

`.claude-plugin/marketplace.json`:

```json
{
  "name": "tacsop",
  "description": "Session, planning, testing and claim discipline for Claude Code",
  "owner": {"name": "John Hutchison"},
  "plugins": [
    {
      "name": "sop",
      "description": "Core workflow: session commands, test-first, claim checks, four agents",
      "source": "./",
      "strict": false,
      "skills": [
        "./.claude/skills/shift-left-testing",
        "./.claude/skills/verifying-claims",
        "./.claude/skills/maintaining-the-common-operating-picture",
        "./.claude/skills/using-topic-branches",
        "./.claude/skills/recording-architecture-decisions",
        "./.claude/skills/maintaining-project-context",
        "./.claude/skills/maintaining-ubiquitous-language",
        "./.claude/skills/traversing-the-knowledge-base",
        "./.claude/skills/writing-simple-and-direct"
      ],
      "commands": ["./.claude/commands/"],
      "agents": [
        "./.claude/agents/test-runner.md",
        "./.claude/agents/code-reviewer.md",
        "./.claude/agents/proposer.md",
        "./.claude/agents/python-prototyper.md"
      ],
      "hooks": {
        "PostToolUse": [
          {"matcher": "Write|Edit", "hooks": [{"type": "command", "command": "\"${CLAUDE_PLUGIN_ROOT}\"/.claude/hooks/post-tool-shift-left-audit.sh", "timeout": 10}]}
        ],
        "SessionStart": [
          {"hooks": [{"type": "command", "command": "\"${CLAUDE_PLUGIN_ROOT}\"/.claude/hooks/session-start-kernels.sh", "timeout": 10}]}
        ]
      }
    }
  ]
}
```

A repo installs it with:

```bash
claude plugin marketplace add jhutchison0/tacsop --scope project
claude plugin install sop@tacsop --scope project
```

It updates with `claude plugin marketplace update tacsop`, then `claude plugin update sop@tacsop --scope project`.

### A9. Kernel hook (task 2b)

`.claude/hooks/session-start-kernels.sh`, mode 100755. The hub's own `settings.json` does not register it, because the hub already loads its `CLAUDE.md`.

```bash
#!/bin/bash
# SessionStart: send the house-style kernels to a repo that takes them from the plugin.
# The hub's CLAUDE.md is the one source; this prints four of its sections and always exits 0.
set -uo pipefail
source_file="${CLAUDE_PLUGIN_ROOT:-}/CLAUDE.md"
command -v jq >/dev/null 2>&1 && [ -f "$source_file" ] || exit 0
kernels=$(awk '/^## /{keep = ($0 ~ /^## (Prose|Figure|Claim|Picture) Style$/)} keep' "$source_file")
[ -n "$kernels" ] || exit 0
jq -n -c --arg ctx "$kernels" '{hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
exit 0
```

### A10. Seed list (task 2c)

The prototype copied 27 files, wrote an empty `docs/tasks.md` and a one-row `docs/gaps.md`, and renamed the package in each. Its suite ran 93 tests.

- **Root**: `CLAUDE.md`, `CONTEXT.md`, `LANGUAGE.md`, `LICENSE`, `pyproject.toml`, `.gitignore`, `.gitattributes`, `.env.example`, `config/project.yaml`
- **Formats**: `docs/session-doc-format.md`, `docs/adr/ADR-FORMAT.md`, `docs/plans/CONOP-FORMAT.md`, `docs/plans/OPORD-FORMAT.md`
- **Package**: both `__init__.py` files, and `logger.py`, `machine.py`, `gaps.py` under `utils/`
- **Tests**: `tests/__init__.py`, `conftest.py`, `isolation.py`, `unit/__init__.py`, and the unit tests for isolation, logger, machine, gaps, and package layout

Known work the prototype left:

- `test_gaps.py` failed twice, because it reads `session-end.md` and `sitrep.md` under `.claude/commands/`. Skip those cases when the directory is absent.
- `CLAUDE.md`, `CONTEXT.md`, and `LANGUAGE.md` were copied whole. A seed needs short versions: no kernels, since the hook sends them; no hub mission; and only the glossary terms the core uses.
- `pyproject.toml` still lists the extras for code that did not travel.
- The seed's `.claude/settings.json` was not written. It needs the ask rules and the two install entries.

### A11. OVERWATCH Status Log entry (task 1c)

OVERWATCH is approved and append-only, so its change goes in its Status Log. Replace the two bracketed results with what 0b and 0c measured:

```markdown
- **[date], task 1e split by the lead's ruling of 2026-12-21** (CONOP ARMORY, O1 and O5). The ask rules ship in the hub now, on two checks run at a home machine: [0b: prompt seen, permission mode, Claude Code version] and [0c: sessions, mean, max]. `uv cache clean` joins the list, which closes the P2 task that asked. The work release does not move: 0b and 0d still run on the work terminal, and entry G waits for them. These rules do not cover a deletion made by a test; task 1a's tripwire does.
```

---

## Appendix B: What the Prototypes Did Not Show

- **No live model session used the plugin.** The scratch install had no login. The hooks fired and the files loaded; whether the model follows them is A3.
- **No ask rule was seen to prompt.** The settings loaded, and the replay ran only on two invented transcripts. That leaves A1 and A2.
- **The install came from a local git server**, not from GitHub.
- **Nothing ran on Windows.**
- **`claude plugin details` found the plugin only at user scope.** At project scope it said "not found" while `claude plugin list` showed it enabled. Use `list` there.
- **Two consumers are not the fleet.** F7 describes those two.
