---
description: "Manage the task list, and promote work to a TCS, CONOP, or OPORD"
---

# Task — Project Work Tracker

Manage the project task list and escalate work items through the planning framework.

**Military origin**: Task Organization, the practice of structuring work into manageable units with clear ownership, conditions, and standards. Small work stays a task. Complex work gets promoted to a plan.

**Project notes**: if `.claude/project/task.md` exists, read it before you start. It adds to what follows, and where the two differ it wins.

## How To Use

Read the current task file and the user's request, then take the appropriate action.

**Current tasks**:
Read `docs/tasks.md` to see all current tasks. A repo may keep two more files beside it: `docs/tasks-parked.md` for open P3 items and `docs/tasks-completed.md` for the record. Where they exist, a P3 item and a finished item go there, not into a section of `docs/tasks.md`, and a subcommand that names a task looks in the parked file too.

**User's request**: $ARGUMENTS

## Subcommands

Interpret the user's arguments as one of these actions:

### `add <description>` — Add a new task
- Add to the appropriate section (Active, or under a plan heading if specified)
- Assign a priority: `P1` (do now), `P2` (do soon), `P3` (backlog)
- If no priority given, default to `P2`
- A `P3` goes to `docs/tasks-parked.md` where the repo keeps one
- Format: `- [ ] [P2] Description — owner: unassigned`

### `list` or no arguments — Show current tasks
- Read and display `docs/tasks.md`
- Summarize: X active, Y blocked, Z completed recently (from `docs/tasks-completed.md` where the repo keeps one)
- Where `docs/tasks-parked.md` exists, add its count: `grep -c '^- \[ \]' docs/tasks-parked.md`
- Flag any tasks that look stale (no update in 3+ sessions)

### `done <task description or number>` — Complete a task
- Move from Active/Blocked, or from the parked file, to Completed (`docs/tasks-completed.md` where the repo keeps one) with today's date
- Format: `- [x] 2026-03-12: Description`

### `block <task> — <reason>` — Mark a task as blocked
- Move to Blocked section with the blocking reason
- Format: `- [ ] [P2] Description — blocked: reason`

### `unblock <task>` — Move a blocked task back to Active

### `promote <task>` — Escalate a task to a planning document
- Evaluate the task against the Escalation Ladder (below)
- Recommend the appropriate document type
- If the user agrees, create a skeleton document in `docs/plans/` using the template: for a CONOP, `docs/plans/CONOP-FORMAT.md` in this repo if it exists, else `${CLAUDE_PLUGIN_ROOT}/docs/plans/CONOP-FORMAT.md`; for an OPORD, `docs/plans/OPORD-FORMAT.md` in this repo if it exists, else `${CLAUDE_PLUGIN_ROOT}/docs/plans/OPORD-FORMAT.md`
- Link the task to the new document
- The plan must exist and reach Approved **before** its first wave launches: a plan written after the build documents, it does not plan
- Every exit/kill-criterion in the plan carries a named owner; an ownerless criterion defers itself indefinitely

### `plan <task>` — Say which level a task needs, and why
- Run the task through the Decision Point Guidance (below) and recommend a level
- Write nothing; `promote` creates the document

### `update <task> — <note>` — Add a status note to a task

### `assign <task> — <owner>` — Assign ownership

### `brief` or `backbrief` — Generate a backbrief
- Summarize what's been accomplished since last session (finished items are in `docs/tasks-completed.md` where the repo keeps one)
- List open decisions and blocked items
- Recommend next actions

## Escalation Ladder

### Level 1: Task (single item in `docs/tasks.md`)
**When**: One person, one session, clear action.

**Indicators it should stay a Task**:
- Can explain in one sentence
- No design decisions needed
- Touches 1-3 files
- No dependencies on other work

### Level 2: TCS — Task, Condition, Standard
**When**: Multi-step task with measurable acceptance criteria.

TCS is also the **universal task specification unit**: every task within a CONOP or OPORD is written at TCS detail level. The document type escalates the frame; the task granularity stays consistent.

**Promote from Task when**:
- Needs explicit pass/fail criteria
- Multiple files across 2+ directories
- Has preconditions that must be verified

**Format**: Add TCS table to the task entry:
```
| Task | Purpose | Condition | Standard |
|------|---------|-----------|----------|
| Add new util | Pipeline lead, deciding whether a run's inputs are usable | Given valid input | Returns expected output, type-hinted, docstring |
| Handle errors | Same lead, deciding whether to rerun or discard | Given invalid input | Raises appropriate exception, logs warning |
```

**Purpose** names who gets the output and what decision it informs. Fill it before planning the work; if you cannot, ask. The task spec is where wrong-question work costs least to catch: a walkthrough built when the need was a calibration cost a session, and Condition and Standard never ask what the output is for.

### Level 3: CONOP — Concept of Operations
**When**: Multi-wave plan with design decisions or multiple agent teams.

**Promote from TCS when**:
- Multiple waves of work that could run in parallel
- Design decisions needed before coding
- Touches 4+ components or introduces new architecture
- Will span multiple sessions

Every task within the CONOP is specified at TCS detail level.

**Format**: `docs/plans/conop_<PROWORD>_<descriptive_name>.md` (e.g., `conop_pathfinder_decision_science_gaps.md`). First line of the doc: `# CONOP PATHFINDER — Decision Science Gaps`. Template and section standard: `docs/plans/CONOP-FORMAT.md`.

### Level 4: OPORD — Operations Order
**When**: Strategy is decided (CONOP approved), now executing a multi-wave operation.

**Promote from CONOP when**:
- CONOP's design decisions are resolved
- Waves must run in defined sequence
- Need to track wave-by-wave completion with checkpoints

Every task within the OPORD is specified at TCS detail level.

**Format**: `docs/plans/opord_<PROWORD>_<descriptive_name>.md`. Often inherits the parent CONOP's proword. First line: `# OPORD PATHFINDER — <descriptive name>`. Template and section standard: `docs/plans/OPORD-FORMAT.md`.

## Prowords

CONOPs and OPORDs get a **proword**: a short, memorable handle for referring to a plan by a single word in conversation instead of a filename or topic phrase. TCS items do not (too small; would dilute the signal).

**Form**: 2–3 syllable concrete noun with a NATO-phonetic-adjacent feel (pronounceable, unambiguous on a radio). Solo by default (WIZARD, COMPASS, PATHFINDER); modifier+noun when you want flavor (IRON WIZARD, NIGHT COMPASS).

**Picking**: Roll your own. No approved word list: the whole point is a handle memorable to the people using it. Avoid reusing a proword from an open plan; reuse is fine once that plan closes.

**Scaling** (preserved for future use, not currently needed in this template): If work ever escalates above OPORD into a multi-OPORD campaign, the campaign gets a proword and child OPORDs inherit a themed family: CAMPAIGN THUNDER contains OPORD THUNDER STRIKE and OPORD THUNDER BOLT. Same pattern can name waves inside a single OPORD if useful. This convention does not apply to lower-level nouns (objectives, routes, targets); leave those to the downstream project that actually needs them.

## Terminology: Phases vs Waves

- **Phase** — Strategic roadmap milestone (e.g., `build_phases` in `project.yaml`). Phases live outside CONOPs and OPORDs.
- **Wave** — Tactical parallel execution unit within a CONOP or OPORD. Agent teams deploy in waves.

A campaign-level OPORD may contain phases of waves, but this is deliberate and infrequent. Default to waves within orders; reserve phases for the roadmap.

## Decision Point Guidance

```
1. Can I explain this in one sentence?           → Yes: Task
2. Do I need pass/fail criteria?                  → Yes: TCS minimum
3. Are there design decisions to make?            → Yes: CONOP
4. Are there multiple parallel tracks?            → Yes: CONOP
5. Is the strategy decided, just need to execute? → Yes: OPORD
6. Does it span multiple sessions?                → Yes: CONOP or OPORD
```

## Backbrief Format

```
BACKBRIEF — [Date]
==================

SITUATION:
  Active tasks: X
  Blocked tasks: Y
  Completed this session: Z

ACTIONS TAKEN:
  - [What was done]

RESULTS:
  - [Outcome]
  - [Test status]

RECOMMENDATIONS:
  - Next priority: [task]
  - Consider promoting: [task] → [CONOP/TCS]
```

## File Location

Task list: `docs/tasks.md`, with `docs/tasks-parked.md` and `docs/tasks-completed.md` where the repo keeps them

If the file doesn't exist, create it with the initial template structure.
