# Propagation Protocol

How doctrine travels from this repo to the repos that follow it. Rewritten 2026-12-24, when the first fifteen moved to the plugin.

**Audience**: anyone changing a file that other repos draw from here.

**Authority**: this protocol is itself doctrine. Changes to the protocol go through the protocol.

---

## What Counts as Doctrine

Not every change in `tacsop` is doctrine. A change is **doctrine** if it satisfies all three:

1. **Cross-cutting**: it changes how multiple repos *should* be set up, not just how this repo *is* set up.
2. **Convention-bearing**: it codifies a way of working (naming, layout, agent behavior, skill structure, workflow) rather than a local utility implementation.
3. **Designed for adoption**: it's something we would tell a downstream maintainer to adopt, not just something we did.

A pyproject.toml minimum-Python bump that is intentionally cross-repo? Doctrine.
A new Slack webhook integration in `slack.py`? Not doctrine (utility code, opt-in).
A change to `.claude/skills/SKILLS_FRAMEWORK.md`? Doctrine.
A new test for `geo.py`? Not doctrine (local quality).

If unsure, ask: *would I expect a downstream maintainer to apply this?* If yes, doctrine.

---

## The Channel Is the Plugin

`.claude-plugin/marketplace.json` lists what the `sop` plugin ships: the session commands, the shared agents, the shared skills, two hooks, and the four style kernels. A repo on the plugin holds no copy of any of them.

1. **Work lands on `main`, and no machine follows `main`.** Before a change to a shipped file is pushed there: a failing test first, one `code-reviewer` pass, the suite green with and without `CI=true`, and `/pcc` clean. A gate surface (a hook, `/pcc`, `/pci`) lands in a commit of its own.
2. **Say what changed** in `CHANGELOG.md`, in words a maintainer elsewhere can use. Mark a renamed command, a removed skill, or a changed default as breaking.
3. **A release moves `stable`, on the user's word.** `stable` is a pointer to a commit on `main`. Nobody commits to it. Read what it will carry, then push a named commit, not whatever `main` is by then:

   ```bash
   git fetch origin && git log --oneline origin/stable..origin/main && git diff --stat origin/stable origin/main
   new=<commit>; tag=release-$(date +%Y%m%d-%H%M)
   git merge-base --is-ancestor "$new" origin/main && git tag "$tag" "$new" && git push --atomic origin "$tag" "${new}:refs/heads/stable"
   ```

4. **Every machine follows.** Each has one install (`README.md`, "Set Up a Machine") that updates itself within about ten minutes of a session's first message; the next session uses it. `/sop:session-start` prints the commit it runs.
5. **Undo by moving `stable` back** to the last good release. Machines follow it down the same way. Then revert the bad commit on `main`, or the next release ships it again.

   ```bash
   git fetch origin --tags && git tag -l 'release-*'
   git push --force-with-lease=stable:<bad commit> origin <good commit>:refs/heads/stable
   ```

A repo's settings name neither the source nor the branch. A repo's own marketplace entry outranks the machine's and stops its update, so `owed.sh` asks for it to go.

## What a Plugin Cannot Do

Some changes live in the repo itself: a line in its `.gitignore`, a file under `tests/`, a CI flag. One question decides: **must a person do something in the repo that a plugin update cannot?**

If yes, add a check to `scripts/owed.sh`. It reads the repo and prints one line while the work is owed. `/sop:session-start` runs it, and a finished check goes quiet by itself. A check needs three things: what to do, in one line; a test that a repo owing it hears it and no other; and a reason it matters to a repo that is not this one. A repo refuses a check by naming it in `.claude/project/declined`.

## What a Repo Keeps

What is true of one repo alone sits in that repo, in `.claude/project/<command or agent>.md`. The shared file reads it first. A second copy of a shared file is drift waiting to happen.

## Lessons Flow Up

`/sop:session-end` appends a shared lesson to the repo's `.claude/upstream-lesson.md`. The hub collects those lines on a visit to the machine and turns them into tasks here.

## Bringing a Repo Over

```bash
.venv/bin/python scripts/migrate_to_plugin.py <repo>            # shows the plan; --write applies it
.venv/bin/python scripts/split_tasks.py <repo>                  # the task list in three files; --write applies it
```

Then a person sorts each edited copy the script names. The order that moved the first fifteen, with its merge and undo steps, is [opord_armory_fleet_migration.md](plans/opord_armory_fleet_migration.md). To see where a machine stands:

```bash
grep -l '"sop@tacsop": true' ~/projects/*/*/.claude/settings.json                                      # repos that turn it on
jq -r '.plugins["sop@tacsop"][] | "\(.scope) \(.version)"' ~/.claude/plugins/installed_plugins.json   # one line, "user <commit>", when set up
```

On a machine with no such line, those repos have no commands, agents, or house style. `claude plugin list` says "enabled" all the same, so do not go by that. The line in each repo's `CLAUDE.md` has the session say so.

## The Old Channel

Until 2026-12-24 this hub pushed dated entries from `docs/doctrine-updates.md` into each repo as `.claude/upstream-update.md`. The log is closed. `scripts/propagate_doctrine.py` is frozen: it skips a repo on the plugin, and nothing should be sent with it. It goes when the last machine has migrated.

A repo the hub must not write into is listed in `config/project.yaml` under `propagation.exclude`, as its path under `~/projects`. `migrate_to_plugin.py` honors that list.

## Words

What reaches another repo uses the civilian vocabulary of `LANGUAGE.md`'s crosswalk where a reader there may not know ours. The shipped commands explain their own names.

---

## Roster (history)

Current known downstream consumers (as of 2026-10-18, by name only; discovery is automatic):

`paperboy`, `fema_cria`, `flood_model`, `rmi-reboot`, `shark`, `agent-eval`, `beesly-equilibrium`, `elephant-graveyard`, `magic-movies`, `project-megan`, `quest-engine`, `tactics-game`, `contract-knowledge-graph`, `velocity-scoring`, `fps/maut_platform`, `aar_ai_pipeline`, `ldrd2025_ai_pipeline`, `tc_hurr_risk_modeling`, `veil-engine` (bootstrapped 2026-07-26 from the template at `5f70a48`; successor to `elephant-graveyard`), `stx-server` (bootstrapped 2026-08-26 from the template at `7074f90`; FLL home practice server), `propter` (bootstrapped 2026-08-30 from the template at `9d43c52`), `schelling-point` (bootstrapped 2026-09-27 from the template at `54a86a0`; game theory curriculum, personal), `hallmark` (bootstrapped 2026-10-13 from the template at `2750d33`; software-disclosure pre-fill tool, rebuilt from a standalone original; its delivery mark was seeded at bootstrap), `urd` (bootstrapped 2026-10-18 from the template at `2750d33` per its CONOP's import manifest, with subtractions: no utility package, no audit hook, no CI; the household photo service; its delivery mark was seeded at bootstrap), `skald` (bootstrapped 2026-11-09 from the template at `0d9b2fc`; a purchased Twine game's mod and Godot-port framework, personal; its games live outside its git; its delivery mark was seeded at bootstrap)

The live list comes from the commands above, per machine. No command lists the whole fleet (gap G3).

---

**Last Updated**: 2026-12-24 (rewritten for the plugin channel; the earlier text is in git before this date)
