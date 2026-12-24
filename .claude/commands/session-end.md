---
description: Close the session with checks, commit, push, task list, session doc
disable-model-invocation: true
---

# Session End Workflow

Guide me through ending this development session properly.

**Project notes**: if `.claude/project/session-end.md` exists, read it before you start. It adds to what follows, and where the two differ it wins.

## Step 1: Review Changes
- Run `git status` to see all modified and untracked files
- Run `git diff` to review the actual changes
- Identify any files that shouldn't be committed (secrets, temp files, etc.)

## Step 2: Pre-Code Check (PCC)

Run the full `/pcc` checklist before committing. The authoritative check list is the `/pcc` command itself; do not re-enumerate it here, because a copy drifts. Two session-end extras `/pcc` does not cover:

1. **Large files** - No model files (.bin, .pkl, .pt, .pth, .h5, .onnx, .safetensors, .parquet) staged
2. **Config validation** - `config/project.yaml` parses correctly

**If PCC fails**: Fix issues before proceeding to commit.

**If PCC passes but changes are significant** (new module, schema changes, API changes): Consider running `/pci` for deeper inspection.

See `/pcc` for the full checklist and output format.

## Step 3: Commit
- Stage appropriate files
- Write a descriptive commit message using `[area]` tags:
  - `[util]` - utility module changes
  - `[config]` - configuration changes
  - `[doc]` - documentation updates
  - `[fix]` - bug fixes
  - `[refactor]` - code restructuring
  - `[test]` - test additions/changes
  - `[infra]` - project infrastructure (.claude/, CI, etc.)
  - `[gate]` - a hook, a setting, or a check, committed alone (`/pcc` check 6)
- Example: `[util] Add retry logic to slack webhook posting`
- Push to the current branch

## Step 4: Update Task List
- Read `docs/tasks.md`, and `docs/tasks-parked.md` where the repo keeps one and the session touched a P3 item. Update them based on this session's work:
  - Mark completed tasks with today's date: `- [x] YYYY-MM-DD: Description`, and move them to `docs/tasks-completed.md` where the repo keeps one
  - Add any new tasks discovered during the session; a P3 goes to `docs/tasks-parked.md` where the repo keeps one
  - Move blocked tasks if blockers were resolved
  - Flag any tasks that should be promoted (use the `/task promote` escalation ladder)
- Run `/task brief` mentally — does the backbrief make sense?

## Step 4.5: Update Focus and Gaps
- **The `## Focus` section at the head of `docs/tasks.md`**: rewrite it when the order of the campaign changed. It is intent: what comes next, in order, with absolute dates. It holds no count and no status, because a kept number reads as current after it stops being true; a step that needs a number names the command that measures it. A repo without the section starts it here.
- **`config/project.yaml`** is identity (name, version, phases, machines, paths). Touch it only when one of those changed. Do not record the session there: the last session is the newest file in `docs/sessions/` by name, and the suite, branch, and tools are measured at `/session-start`.
- **docs/gaps.md**, the gap register (rule 5 of the maintaining-the-common-operating-picture skill): add a row for each thing the session found that nobody can see yet, naming the collector that would close it and the decision it blocks. When a collector now covers a gap, or a measurement found it absent, set its Status to `closed YYYY-MM-DD by <pointer>`; when a newer row restates it, to `superseded YYYY-MM-DD by <pointer>`; never delete a row. A defect is a task, not a gap. Step 2 ran before this edit, so run the register's test again after it (here, `.venv/bin/pytest tests/unit/test_gaps.py -q`). A repo without the register starts it with its first row (the skill's `ADOPTION.md`, first slice).
- Include these updates in the commit (amend if needed)

## Step 5: Session Documentation

Create a session doc in `docs/sessions/` with format `YYYYMMDD_descriptive_name.md`.

**Format reference**: `docs/session-doc-format.md` in this repo if it exists, else `${CLAUDE_PLUGIN_ROOT}/docs/session-doc-format.md`. It holds the header template, knowledge-graph relationship types, tag taxonomy, body structure, diagram guidelines.

Quick reminders:
- Date-first filename so sessions sort chronologically.
- Knowledge-graph header: only include relationship fields that actually apply.
- Body must include Summary, Claims, and Next Steps. Other sections (Work Completed, Key Decisions, Pillar Compliance, Commits) are added as the session warrants.
- Prefer Mermaid over ASCII art for any non-trivial diagram (renders natively in GitHub).
- If a traversal informed the session's work, record it in Work Completed as a `KB-graph: <traversal run> → <what it changed or confirmed>` line, in the sub-topic it informed. That line is uptake metric M1 in the traversing-the-knowledge-base skill; a walk with no line cannot be counted. The skill says when to write it.

Search related sessions with `grep -r "#domain" docs/sessions/` or `grep -r "References.*config" docs/sessions/`.

### The Claims table

The session doc carries a `## Claims` table: one row for each claim a reader will act on, per the verifying-claims skill.

- Each row gives the claim, its state (written, tested, deployed, or observed), and what an `Evidence:` line would carry: the command and its output. A claim that could not be checked reads `UNVERIFIED: <blocker>`.
- Re-run the probe now for every claim about the session's end state (tests pass, pushed, merged), and name the commit each row checked. A claim about an earlier moment keeps its original output and says when it was taken.
- The commit that carries this doc cannot be in its own table. Report that push in your final message, with its own `Evidence:` line.
- Under the table, write `Overclaims the user caught this session: N`. Count each claim made to the user that proved false and that the user corrected, asked about, or had already relied on. Zero is a count; write it.
- Below it, write `Overclaims a reviewer caught this session: M`: every other claim a reviewer's re-run refuted. A claim is in N or in M, never both. A claim you retracted yourself, or that a tool refuted before anyone relied on it, is in neither count; its row shows the correction.
- A session that claimed no outcome writes the two count lines alone.

## Step 5.5: Send a Shared Lesson Up

If the session learned something another repo would trip over (a gap in a shared command, a tool that fails in a new way), append one line to `.claude/upstream-lesson.md`, and keep the file in git:

```
LESSON (OBSERVED): <one-line claim> | evidence: <path or command> | origin: <repo>/docs/sessions/<this-session-doc>.md
```

The hub is public and collects these lines, so write the lesson in general words, never a private name, host, or codename. A lesson about this repo alone stays in the session doc. Most sessions have none.

## Step 6: Land the Branch
`main` below means the branch this repo lands work on, which its project notes may name. With no remote, skip every push and say so.
- On `main` (lead-only doc, ADR, or small-refactor work): nothing to merge; the push in Step 3 landed it.
- On a `topic/<scope>-<slug>` branch whose audit gate has passed: merge via merge-commit, push `main`, and delete the branch local and origin in the same step. If the gate has not run, leave the branch and name the gate in the session doc's Next Steps.
- The rules and the commands live in the using-topic-branches skill.

Please walk me through each step, showing me the current state before asking what I want to do.
