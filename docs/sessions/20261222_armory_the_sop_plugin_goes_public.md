# Session: ARMORY, From an Approved Plan to a Published Plugin

**Date**: 2026-12-22 (Muninn)
**Branch**: main, with short topic branches merged and deleted
**Tags**: #session #doctrine #infra #agents #feature #in-progress

**Implements**: [conop_armory_template_fixes_and_pull_channel.md](../plans/conop_armory_template_fixes_and_pull_channel.md), Waves 0 to 2; its Status Log is the detailed record
**References**: the six reviews dated 2026-12-22 in [docs/reviews/](../reviews/), named below; [tasks.md](../tasks.md)
**Follows**: [20261218_a_map_for_a_work_notebook.md](20261218_a_map_for_a_work_notebook.md)

---

## Summary

A new repo can now take this hub's workflow from one plugin, `sop`, installed from the public GitHub repo. Three sessions ran back to back this morning and share this doc, because the first ran out of context before it could close. The first fixed the template (Wave 1). The second built the plugin and the script that seeds a repo on it (Wave 2). The third added a read permission, pushed `main` with the tag `sop-pilot-1`, and saw the plugin work in a live session. Wave 3, the 30-day pilot, waits for the user to name a repo.

## Work Completed

### Wave 1: the template

- **1a, `1cd4cdc`.** The package imports as `myproject`, not `src.myproject`. A worktree on a shared `.venv` had been testing the main checkout's code; the pytest path setting fixes that, and tests hold it.
- **1b, `5933614`.** The audit hook names no package, so it survives a rename. It leaves no log in a repo without a `.claude/` folder.
- **1c, `648bc47`.** Claude Code asks before `git clean`, `mc rm`, and `uv cache clean`. The fifteen rules first planned would have prompted a mean of 17.97 times a session over 29 hub sessions on Nidhogg, so the user chose the short list.
- **1d, `efbc8a4`.** `/session-end` runs only when the user types it.
- **1e, `c4b8278`.** The README's new-repo block runs as written and ends with a green suite. Its review found that a failed clone let the rest of the block run in the reader's own folder; four tests hold the fix.
- **1f, `e8e04f7`.** The task list is three files, so a session start reads about 25,000 tokens (est.), down from about 40,000 (est.).

### Wave 2: the plugin

- **2a and 2b.** `.claude-plugin/marketplace.json` lists ten skills, six commands, four agents, and two hook scripts where they already sit. Shipped text names skills, not paths. One hook sends the four style sections of `CLAUDE.md` to each session and each subagent.
- **2c.** `scripts/new_repo.py` writes a 35-file repo that takes its workflow from the plugin.
- **2d.** The gate (`docs/reviews/20261222_armory_wave2_gate.md`) found that a seeded repo never got the plugin: its settings turn the plugin on, and nothing said to install it. The printed steps and the seed's docs now say so.
- **W1 of the gate, `ca22020`.** Every seeded repo may read the plugin's own cache folder and nothing else. `python-prototyper` built it test-first, `test-runner` ran the suite, and `code-reviewer` probed it twice. The gate's wording covered every plugin this marketplace may ever ship; the rule now names `sop`. Claude Code ignores the rule until someone trusts the clone, so the setup steps say to do that.
- **2e.** Pushed on the user's word, then checked in a live session. The results are in the Claims table.

### What the live check showed

- **Each `/sop:session-start` command asked for permission.** The lead had told the user to start in manual mode. All five commands were issued before the switch to auto took hold. The seed does not carry the hub's blanket `Bash` allow, so a manual session in a seeded repo asks each time; auto mode does not.
- **The user's claude.ai account supplies a second `writing-simple-and-direct` skill.** Its text is older, and the four files it points to are absent. In a repo on the plugin the plain name then opens neither, `Unknown skill: writing-simple-and-direct. Several skills match that name`, and the kernels use the plain name. The app's copy gets a name of its own, `house-prose`, so the clash goes away with no setting in any repo. The hub's skill keeps its name and text.
- **The seed has no file for the override log**, which MOE 1 is read from. Filed in `docs/tasks.md` with the item above.

### Skills from the claude.ai account

The user asked which account skills Claude Code can see, and where the two should overlap. It loads 17 from the account: 15 of Anthropic's and two uploads, `cop-html-deck` and `writing-simple-and-direct`. The sync runs one way, from the account to Claude Code. The recommendation: skills that need a repo stay in Claude Code, document-format skills stay in the account, and the prose skill lives in both under two names. `house-prose` is the app's copy, built from version 1.0.1 of the hub's: the same eight rules, with the banned-word list inside it and the references to repo files taken out. The upload file sits in the gitignored hold folder and is not in the repo.

### A faster suite

The third session ran the suite in parallel parts, one process per file with the two slowest files split by test: 18 seconds, against 48 in one process. The runner compares the tests collected with the tests that ran and fails when they differ. It is a scratch script and is not in the repo.

## Claims

End-state rows were checked again at close, on 2026-12-22. This doc was first committed at `39b4add`; the rows below include the corrections made after it.

| Claim | State | Evidence |
|---|---|---|
| The plugin is on GitHub at the tag `sop-pilot-1` | deployed | `git ls-remote origin 'refs/tags/sop-pilot-1^{}'` → `7ee3927` |
| `main` on GitHub holds the first version of this doc, pushed by the user | deployed | `git ls-remote origin refs/heads/main` → `39b4add`, equal to `git rev-parse HEAD` before the correcting commit |
| The suite passes with this doc's edits, with and without `CI=true` | tested | parallel runner, both ways, on the tree staged for the correcting commit → `collected=1073 ran=1073 {'passed': 1073}` each |
| The published plugin installs from GitHub | observed | clean home folder → `Successfully installed plugin: sop@tacsop (scope: project)`, cache folder `sop/7ee39274c5e0` |
| A live session has the kernels without opening a file | observed | the user's session quoted Claim Style rule 4 word for word; with the plugin off, `claude -p` answered `no "Claim Style" rules are in my context` |
| `/sop:session-start` reaches Step 5 | observed | the session's transcript ends in the tagged summary: "This repo is a fresh seed: one commit, no session history, no tasks, and no git remote. Tests pass." |
| An untested file is logged | observed | `.claude/audits/shift-left-violations.log` in the scratch repo → `MISSING_TEST file=.../src/sop_live_check/greeting.py expected=tests/**/test_greeting.py` |
| `sop:code-reviewer` can quote the prose skill's review protocol | observed | the user's session, in auto mode → "**Critical**: never issued for style" |
| The seeded read rule is what permits that read outside auto mode | observed | `claude -p --permission-mode manual` with a real model: with the rule, the line is quoted from `REVIEWING.md:30`; with the rule removed, `Claude requested permissions to read from ... but you haven't granted it yet` |
| "A session may open either" copy of the prose skill | retracted | False: in a repo on the plugin the plain name opens neither, 3 of 3 runs → `Unknown skill: writing-simple-and-direct. Several skills match that name`. With the account's copy turned off, it opens the plugin's, 2 of 2. The plan entry said this at `39b4add` and is corrected |
| `house-prose` is a valid skill and loads | tested | Anthropic's `quick_validate.py` → `Skill is valid!`; loaded from the zip in Claude Code, it rewrote a test sentence and named its rules |
| `house-prose` works in the Claude app | written | UNVERIFIED: not uploaded when this was written |
| A seeded repo's own suite passes | tested | the printed steps → `95 passed, 2 skipped` |
| Living docs name no missing file, and no private term is in the index | tested | `/pcc` checks 5 and 7 → no output. This machine's term list is short, so check 7 covers little |
| Bash command `mc rm` asks first | tested | UNVERIFIED live: `mc` is not installed on Muninn |

Overclaims the user caught this session: 5

Overclaims a reviewer caught this session: 5

The user corrected none of the five. The first four count because the user had already decided on them, and the fifth because the user's question about it led to the finding.

1. "15 sessions, averaging 1.13 prompts" (0c). It counted subagent transcripts as sessions; the recount gave a mean of 3.25 over 4 sessions.
2. A hook for recursive `rm` would average about 3 prompts a session. It holds only for a hook that traces shell variables; one that reads literal paths comes to 10.59.
3. The read permission "covers only this plugin's files". As first written it covered the whole marketplace folder.
4. Claude "has to ask" before those reads, and unattended runs are refused. In auto mode neither is so.
5. A session may open either copy of the prose skill. In a repo on the plugin the plain name opens neither.

The five a reviewer refuted first: the audit hook matches any `src/<package>/`; the seed's settings enable the plugin; the first wording of the trust step; and two sentences of the W1 log entry that left out the permission mode.

## Key Decisions

| Decision | By | Rationale |
|---|---|---|
| Publish the plugin from this public repo | the user | A review of the 18 commits then unpushed found no secret, no private term, and no new mention of a private repo |
| Three ask rules, not fifteen | the user | The long list would have prompted about 18 times a session |
| The seed allows one read, of the plugin's own folder | the user | Without it, a manual or default `-p` session cannot open a skill's extra files |
| The seed does not get the hub's blanket `Bash` allow | the lead, open to the user | A standing "run anything" is a poor default for every new repo, and auto mode does not need it |
| The session lead makes every `.claude/` edit | the user | `python-prototyper`'s rule against it stays |

## Next Steps

1. The user names the pilot repo to the session lead directly. Its name stays out of this repo.
2. Before the pilot's first session: the user uploads `house-prose` and deletes the account's old copy; then say where the override log lives (`docs/tasks.md`).
3. Seed the pilot with `scripts/new_repo.py` and start its sessions in auto mode. The 30 days run from its first session.
4. If the pilot has not started by 2027-01-31, the user rules on the freeze again.
5. A few host names stand in older public session docs. The details went to the user outside this repo; the choice is theirs.
