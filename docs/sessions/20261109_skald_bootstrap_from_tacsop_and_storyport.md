# Session: skald Bootstrapped from tacsop and storyport; Muninn Rostered

**Date**: 2026-11-09 (Muninn)
**Branch**: main
**Tags**: #session #template #downstream #bootstrap #doctrine #complete

**Documents**: [config/project.yaml](../../config/project.yaml) (the roster), [docs/tasks.md](../tasks.md), [docs/gaps.md](../gaps.md)
**References**: `~/projects/github/skald` (the work product; its `docs/sessions/20261109_bootstrap_from_tacsop_and_storyport.md` is the detailed record); [docs/design/from_template_to_project.md](../design/from_template_to_project.md) (followed with the corrections in the playbook-drift task); [20260927_schelling_point_bootstrap.md](20260927_schelling_point_bootstrap.md) and [20261104_handbook_as_trimmed_tacsop_downstream.md](20261104_handbook_as_trimmed_tacsop_downstream.md) (the trim precedents)
**Follows**: [20261104_handbook_as_trimmed_tacsop_downstream.md](20261104_handbook_as_trimmed_tacsop_downstream.md)

---

## Summary

The hub's newest consumer, `skald`, went from an empty repository holding one zip to a doctrine-complete framework in one session on Muninn, which this session also rostered. The user set three steps: assess the storyport instruction suite a claude.ai agent had built for a purchased Twine game, build a repo framework from tacsop doctrine, and adopt the suite under it. The assessment found the suite sound and its tool working, with one structural defect: it tracked the author's decompiled story in `src/`, which the repository's GitHub remote would upload. The user ruled that `src/` means code and that the repository must serve the next game without learning any; that became skald's ADR-0002 (every game its own local repository under an ignored directory) and ADR-0003 (`AGENTS.md` is the one rule file, `.claude/` additive, the handbook's call of 2026-11-04). Hub-side changes are small: Muninn in the roster, one task filed, two extended, one gap opened, and this doc.

| Metric | Value |
|---|---|
| Hub commit imported | `0d9b2fc`, level with `origin/main` at import |
| Downstream commits | 4 on skald's `main`, nothing pushed |
| Downstream tests in a fresh clone | 265 at its `3cec0e6` |
| Hub findings filed | 1 new task, 2 extended, 1 gap |
| Hub tests at close | measured in the Claims table |

## Work Completed

1. **Muninn rostered.** `/session-start` reported the box absent from `machines:`; the user confirmed a personal workstation, the role fist had assumed on 2026-09-10. `config/project.yaml` gains the entry; the roster tests pass.
2. **skald bootstrapped** (its own session doc holds the detail). Trimmed as fist and the handbook were: four Level 0 agents, three teams, six commands, nine skills, the hook retargeted, the delivery mark seeded with all 17 hub headings. True src layout. storyport's docs rewritten by counted replacements, its tool on pytest, three mechanical defects fixed test-first (deploy flattening media, a test target that could not fail, a gate table silent on the rule the code applied). A fresh clone runs the suite with no game present.
3. **Findings filed** in `docs/tasks.md`: a P3 task for Level 0 skill files that carry hub-specific text; the playbook-drift task extended with this bootstrap's corrections; the roster task notes Muninn. `docs/gaps.md` gains G18 (written as G14 on 2026-11-09 and renumbered when this doc was committed on 2026-11-21, because another machine had taken G14 on 2026-11-15): the hub suite collects a different count on Muninn than the 2026-11-04 record from titanx at the same commit, and nothing has traced why.

## Findings

**Level 0 skill files are not clean of the hub.** `ENFORCEMENT.md` and `SCRIPTS.md` name `src/myproject/`; the ubiquitous-language skill names this hub's glossary sections. A downstream has to edit Level 0 content to adopt it, which is the drift `SKILLS_FRAMEWORK.md` forbids. The handbook edited the same files on 2026-11-04; skald did again. Filed.

**A zip's files arrive read-only.** `cp` preserved mode 0444 from the unpacked archive; a `>` redirection then fails while `sed -i` and `git archive` succeed, and the two failures looked like one success until a grep checked. The playbook task now says `chmod u+w` after import.

**The hook's exec bit survived `git archive | tar -x` on Linux.** The 2026-08-27 lesson (re-set the bit after import) came from a Windows-path `cp`; the playbook should say which import path loses it.

**Two boxes, two suite counts at one commit.** Muninn ran 566 and skipped none; titanx recorded 528 and 5 skipped at the same HEAD. Flagged at session start as a surprise and not traced; G18 names the collector.

## Claims

| Claim | State | Evidence |
|---|---|---|
| Muninn resolves from the roster | tested | `.venv/bin/python -m src.myproject.utils.machine` → `Muninn (workstation, personal)`; `.venv/bin/pytest -q -k "machine or state_block"` → `43 passed, 523 deselected` |
| The hub suite passes at close, after the roster, task, and gap edits | tested | `.venv/bin/pytest -q` → `566 passed, 1 warning in 7.51s` |
| skald's suite passes in a fresh clone with no game present | tested | in a clone of skald's `3cec0e6`: `.venv/bin/pytest -q` → `265 passed in 3.58s` (its session doc carries the full command) |
| skald has four commits and nothing pushed | observed | `git -C ~/projects/github/skald log --oneline -4` → `4439521` at the top; `git rev-parse --verify -q origin/main` there → no such ref |
| Nothing is committed in tacsop this session | observed | `git status --porcelain` → `config/project.yaml`, `docs/tasks.md`, `docs/gaps.md`, and this doc modified or untracked, for `/session-end` to commit. That `/session-end` did not run; the commit was made on 2026-11-21 after a fast-forward over 24 commits, with the gap renumbered |

Overclaims the user caught this session: 0

Overclaims a reviewer caught this session: 0

## Commits

| Hash | Subject |
|---|---|
| (at `/session-end`) | [doc] Roster Muninn; file skald's bootstrap findings; gap G18; session doc |

## Next Steps

- `/session-end` to commit the roster, the task and gap edits, and this doc.
- skald: install tweego on Muninn, then the first game under its `games/` and the gate read (its Focus, step 1).
- The Level 0 skill-content task (P3) and the playbook-drift task (P2) now carry this bootstrap's corrections.
