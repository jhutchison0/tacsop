# From Template to Project

**Audience**: A developer who just cloned this repo and needs to ship something real.

**What this document is**: A concrete playbook for turning the template into your project. Read it once, then use the Day-1 checklist to get your hands dirty.

---

## 1. Overview

This template gives you a working Python project scaffold with zero wasted code. What you get on clone:

- `src/myproject/` package with utility modules and a decision-science subpackage
- `pyproject.toml` with optional dependency groups (install only what you need)
- pytest infrastructure with unit and integration tests (`fail_under = 50`); `.venv/bin/pytest --co -q | tail -1` gives the count
- Claude Code workflow: 6 session commands, **5 prepositioned agents** (proposer, code-reviewer, decision-scientist, python-prototyper, test-runner), PCC/PCI quality gates
- **Doctrine infrastructure**: `LANGUAGE.md` (project glossary), `CONTEXT.md` (one-page project identity), `docs/adr/` (architecture decision records with ADR-0001 as worked example), `docs/session-doc-format.md` (session-doc spec), and a `PostToolUse` audit hook for test-first enforcement
- Skills Framework v2 with 6 portable Level 0 skills in directory form (shift-left-testing, configuration-management, python-venv-management, maintaining-ubiquitous-language, maintaining-project-context, recording-architecture-decisions)
- Design pillars, roadmap, and task escalation framework ready to fill in

What you do **not** get: a CI pipeline. That gap is documented in Section 11.

**Why it exists**: Starting a Python project from scratch means making a dozen identical decisions every time: how to structure packages, how to handle optional deps, whether to use src-layout, how to set up logging, how to run parallel tasks, how to enforce TDD, what vocabulary to use. This template makes those decisions once so you can focus on the domain.

**The model**: `config/project.yaml` is the runtime source of truth. `pyproject.toml` is the packaging source of truth. `CONTEXT.md` is the narrative source of truth (what your project IS). `LANGUAGE.md` is the vocabulary source of truth (what your terms MEAN). They do not overlap. Everything else (agents, commands, skills, hooks) is workflow infrastructure that guides how you work, not what you build.

---

## 2. Day-1 Checklist

Do these steps in order. Every file that needs changing is listed.

### Step 1: Run the README's block

Paste the block under "Line of Effort 1" in the [README](../../README.md), with your project's name on its first line. It clones the template, renames the package everywhere, clears the hub's sessions, reviews, plans, tasks, and gaps, makes the first commit, builds `.venv`, and runs the suite. `tests/integration/test_new_repo_block.py` runs its file steps on every suite run here, so the block is the authority and this guide does not repeat it.

The block says which names work. The name becomes the import name: `from newname.utils.logger import get_logger`. The rest of this guide calls it `$NEW`.

The audit hook needs no edit. It covers any `src/<package>/`.

### Step 2: Update project metadata

The block set the name. The rest of the metadata is yours to set:

| File | What to set |
|---|---|
| `pyproject.toml` | `description`, and `authors = [{name = "Your Name", email = "you@example.com"}]` if you want it |
| `config/project.yaml` | `project.description`; and `machines:`, which still lists the hub's machines (keep `unknown`) |

### Step 3: Finish the environment

The block installed the base and test dependencies. Add the extras for the utilities you keep, and your secrets:

```bash
uv pip install --python .venv -e ".[excel]"            # If keeping excel.py
uv pip install --python .venv -e ".[slack]"            # If keeping slack.py
uv pip install --python .venv -e ".[database]"         # If keeping database.py
uv pip install --python .venv -e ".[weights]"          # If keeping weights.py
uv pip install --python .venv -e ".[decision-science]" # If keeping the decision_science subpackage
cp .env.example .env                                   # Then fill in any secrets you need
```

The audit hook requires `jq` (§4). Install it system-wide:
```bash
command -v jq || sudo apt-get install jq    # Linux
command -v jq || brew install jq            # macOS
```

### Step 4: Strip what you don't need

Remove unused modules, their tests, and their dependency groups. Be ruthless; see §5 for guidance on what to keep vs. remove. The doctrine artifacts (LANGUAGE.md, CONTEXT.md, ADRs, the skills directory) are **not** candidates for removal: they get filled in (see Step 5), not deleted.

```bash
# Example: removing geo.py
rm src/$NEW/utils/geo.py
rm tests/unit/test_geo.py
# Remove the dep group from pyproject.toml if one exists
```

The block already cleared the hub's records. What is left to clean up:

| Action | Why |
|---|---|
| Keep `docs/plans/CONOP-FORMAT.md` and `docs/plans/OPORD-FORMAT.md` | `/task` builds plans from them |
| Delete `docs/design/from_template_to_project.md` once you finish it | It's template scaffolding |
| Delete the hub's files, all seven together (list below) | **Unless your project will itself serve as a doctrine source to other repos** (rare), these belong to the hub repo only |
| Clean `.claude/README.md` of template-specific wording | Update agent roster and scope matrix for your project |
| Remove the `all` dep group from `pyproject.toml` if it points to groups you deleted | Dead indirection |
| Preserve `.claude/commands/`, `.claude/skills/`, `.claude/hooks/`, `.claude/teams/`, `.claude/agents/` intact | These carry workflow logic, not template scaffolding |

```bash
# The hub's files. The tests go with the scripts they test.
rm docs/doctrine-updates.md docs/propagation-protocol.md docs/adr/0002-rename-repository-to-tacsop.md \
  scripts/propagate_doctrine.py scripts/adopt_doctrine.py \
  tests/unit/test_propagate_doctrine.py tests/unit/test_adopt_doctrine.py
```

Delete the `propagation:` block from `config/project.yaml` in the same step; only those scripts read it.

`/pcc` check 5 then prints a MISSING line for each of these that `CLAUDE.md`, `CONTEXT.md`, or `LANGUAGE.md` still names. Step 5 clears them.

### Step 5: Fill in the doctrine artifacts (do not skip)

These files ship as templates. Fill them in now, before they pollute every agent session with `utils`-specific content.

| File | Action |
|---|---|
| `CONTEXT.md` | Replace every section's body with your project's content. Keep section headings (Identity, Mission, Current State, Constraints, Key Relationships, Reading Order, Distinguishing Table). The Constraints section lists `utils`'s Pillars — replace with yours (see §6). |
| `CLAUDE.md` | It loads into every session and still describes the template. Rewrite Project Overview and Project Structure for your project. Keep the style kernels and the workflow sections. |
| `LANGUAGE.md` | Delete the example sections (Decision Science, Agent Framework, Escalation Ladder, Governance & Propagation, Workflow Artifacts). Add 3–5 terms your project actually uses. Structure stays: bold term, one-line definition, `_Avoid:_` synonyms when ambiguity exists. |
| `docs/adr/0001-directory-form-mandatory-for-new-skills.md` | Update the `Decision-maker(s)` field to name your team. The decision itself carries over because you are adopting Skills Framework v2. |
| `docs/design/pillars.md` | Either fill in this template stub with your project's actual pillars OR delete it and rely on `CONTEXT.md` + `config/project.yaml` `design_pillars:` as the canonical home (recommended; less duplication). |

See §3 for what each doctrine artifact is and why it matters.

### Step 6: Check the test-first audit hook (do not skip)

The hook needs no configuration, but it stays silent when `jq` is missing or its executable bit is lost, so see it work once:

```bash
command -v jq || echo "INSTALL JQ FIRST"
chmod +x .claude/hooks/post-tool-shift-left-audit.sh    # the bit is lost on Windows / core.fileMode=false

# Edit any file in src/$NEW/ through Claude Code, then look for a fresh entry
tail -1 .claude/audits/shift-left-violations.log
```

### Step 7: Verify tests pass

```bash
.venv/bin/pytest
```

You should see all remaining tests pass. The suite was green at the end of Step 1, so a failure here comes from something you removed or edited since.

### Step 8: Update the task list

The block left `docs/tasks.md` with one Focus step and empty sections. Add your first real tasks here.

### Step 9: Commit the setup

```bash
git add -A
git commit -m "[config] Fill in doctrine artifacts; drop unused modules"
```

This is your project's starting line. Everything before this point is template. Everything after is yours.

---

## 3. Doctrine Infrastructure

The 2026-05-19 doctrine cycle added four categories of infrastructure that every project cloned from this template inherits. Unlike utility modules (`geo.py`, `excel.py`), **these are not optional**. They are the foundation for how agents and humans understand your project. You do not remove them; you fill them in for your project.

### LANGUAGE.md — your project's glossary

`LANGUAGE.md` at the repo root is a one-sentence-per-term glossary of your project's domain vocabulary. It prevents agents from using two words for the same thing and stops reviewers from disagreeing about terminology mid-review.

**What to do**: The template ships with the `utils` project's terms (decision science, escalation ladder, governance). Replace the example sections with your project's actual domains. Keep the meta-structure (bold term, one-line definition, `_Avoid:_` synonyms when ambiguity exists). Remove any section that does not apply to your domain.

The `maintaining-ubiquitous-language` skill (`.claude/skills/maintaining-ubiquitous-language/SKILL.md`) handles ongoing maintenance: agents invoke it when new terms emerge or definitions go stale.

**Minimum viable LANGUAGE.md on Day 1**: delete every example section, add 3–5 terms your domain actually uses, ship it. Grow it as your vocabulary stabilizes.

### CONTEXT.md — what your project is

`CONTEXT.md` at the repo root is a one-page narrative covering project identity, mission, current state, key constraints, and the reading order for new contributors and agents. It is the first file any agent or human should read when introduced to your project.

**What to do**: Replace every section's body with your project's content. The structure (Identity, Mission, Current State, Constraints, Key Relationships, Reading Order, Distinguishing Table) is intentionally preserved because it is the template's value, not the `utils`-specific content filling it.

Critical substitution: the Constraints section currently lists `utils`'s three Pillars. Replace with your project's Pillars (see §6).

The `maintaining-project-context` skill handles ongoing maintenance.

### ADR system — recording decisions that matter

Architecture Decision Records live in `docs/adr/NNNN-slug.md`. The triple-filter gate is the central discipline: write an ADR **only when** a decision is (1) hard to reverse, (2) surprising without context, and (3) the result of a real trade-off between genuine alternatives. All three must be true. If any one fails, document in a commit message or session doc instead.

The template ships with:
- `docs/adr/ADR-FORMAT.md` — the format spec.
- `docs/adr/0001-directory-form-mandatory-for-new-skills.md` — a worked example. The decision applies to your repo because you are adopting Skills Framework v2; update the `Decision-maker(s)` field to attribute local adoption.

The `recording-architecture-decisions` skill refuses to write an ADR when any filter condition fails; it will redirect you to a commit message or session doc instead.

**Day-1 action**: no new ADRs needed. ADR-0001 (re-attributed) is your starting record. Write your next ADR when the first genuinely hard-to-reverse, surprising, contested decision arises.

### Skills Framework v2 — how skills are organized

`.claude/skills/SKILLS_FRAMEWORK.md` defines the current skill layout. Three rules:

1. **Directory form is mandatory** for all new skills (per ADR-0001). A skill is `.claude/skills/<name>/SKILL.md` plus optional sidecars. Single-file form is retained only for the three legacy skills already migrated.
2. **Progressive disclosure**: SKILL.md is the entry point, stays small (target <150 lines). Topical content lives in sidecar files loaded on demand.
3. **YAML frontmatter** on every SKILL.md (`name`, `description`, `version`, optional `allowed-tools` / `model`).

Level 0 skills (`shift-left-testing`, `configuration-management`, `python-venv-management`, `maintaining-ubiquitous-language`, `maintaining-project-context`, `recording-architecture-decisions`) are portable; do not modify them. Add Level 1 project-specific skills as your domain requires.

### Propagation protocol — for hub repos only

`docs/propagation-protocol.md` governs how a hub repo propagates doctrine to downstream consumers. The `utils` template is the only current hub. **Your project is a downstream consumer, not a hub.** Delete the hub's files on Day 1 (Step 4 lists them) unless you have a specific reason to be a hub yourself.

---

## 4. Test-First Enforcement Layer

The `shift-left-testing` skill describes the discipline (write a failing test, then the minimum implementation that passes it, then the next slice). The enforcement layer makes it stick even when agents don't read the skill. This section explains the mechanism and how to widen what it covers.

### The PostToolUse audit hook

A shell script at `.claude/hooks/post-tool-shift-left-audit.sh` fires after every `Write` or `Edit` tool call. For any edit to a file in `src/<yourpkg>/**/*.py`, the hook looks for a corresponding test file at `tests/**/test_<basename>.py`. If no test partner exists, it logs a `MISSING_TEST` entry to `.claude/audits/shift-left-violations.log` and emits a warning the agent sees in its tool result. **The hook never blocks**: it produces an audit trail, not friction.

The full enforcement gradient (probabilistic → deterministic, six layers) is documented in `.claude/skills/shift-left-testing/ENFORCEMENT.md`. Short version: hard-block hooks were rejected because false-positive risk on legitimate refactors / config edits outweighs the determinism gain, and agents route around them trivially. The soft audit produces durable evidence without false positives. Reasoning: `docs/reviews/20260519_pass4_enforcement_maut.md` (the MAUT that picked the soft design).

### What the hook covers

The hook names no package. It audits every `src/<package>/**/*.py` in the repository, including a nested tree such as `backend/src/<package>/`, and skips `tests/`, `__init__.py`, and `conftest.py`. One pattern in `.claude/hooks/post-tool-shift-left-audit.sh` decides this:

```bash
case "$prefix$basename" in
    /tests/*) exit 0 ;;
    */src/*/*.py) ;;
    *) exit 0 ;;
esac
```

To audit another path, add its pattern with `|`. Paths start at the repository root:

```bash
/scripts/*.py|*/src/*/*.py) ;;
```

**Important**: do **not** write `(scripts|src)`. That is regex/extglob and is invalid in plain bash `case` patterns. The wrong form matches nothing, and the script exits 0 without a word.

### Installation checklist

The template ships all of this. Check it if the log stays empty (Step 6):

1. `jq` is installed: `command -v jq || echo "install jq"`.
2. The hook is executable: `chmod +x .claude/hooks/post-tool-shift-left-audit.sh`.
3. `.claude/settings.json` holds the `hooks.PostToolUse` block, and `.gitignore` holds `.claude/audits/`.
4. Claude Code has loaded the settings: open the `/hooks` menu, or restart the session.

### Per-developer override

Any developer who needs to disable the hook locally can override in `.claude/settings.local.json` (gitignored) with `"hooks": {}`. The shipped `.claude/settings.json` is team-wide. Do not remove the hook from team config to satisfy one person's preference; use the local override.

### Reading the audit log

```bash
# Recent violations:
tail -20 .claude/audits/shift-left-violations.log

# Per-file violation count:
grep MISSING_TEST .claude/audits/shift-left-violations.log \
  | sed 's/.*file=\([^ ]*\).*/\1/' | sort | uniq -c | sort -rn
```

When violations accumulate (e.g., 20+ per month for the same file), `ENFORCEMENT.md` describes when and how to escalate to harder mechanisms.

---

## 5. What to Keep, Evaluate, or Remove

Every utility module is optional unless your project actually needs it. Be ruthless: dead code in a template becomes dead code in your project. **Doctrine artifacts (CONTEXT.md, LANGUAGE.md, docs/adr/, .claude/skills/, .claude/hooks/) are NOT in this category**; see §3 instead.

### Required: Fill in for your project (not removable)

These ship as templates and become yours by filling in, not by deleting. Removing them degrades agent orientation across every future session.

| Artifact | What to do |
|---|---|
| `CONTEXT.md` | Fill in your project's identity, mission, and Pillars. See §3. |
| `LANGUAGE.md` | Replace with your project's domain terms. See §3. |
| `docs/adr/` (with ADR-FORMAT.md and ADR-0001) | Keep. Update ADR-0001's Decision-maker(s). Add new ADRs as warranted. |
| `.claude/skills/` (entire tree) | Keep intact (`cp -r`). Level 0 skills are universal — do not modify. Add Level 1 skills as your domain requires. |
| `.claude/hooks/post-tool-shift-left-audit.sh` | Keep unedited. It covers any `src/<package>/` (see §4). |
| `.claude/settings.json` | Keep. The hook configuration is already correct; do not remove the `hooks` block. The `ask` rules stop for you before `git clean`, `mc rm`, and `uv cache clean`; `tests/unit/test_permission_rules.py` pins them, so change both together. |
| `docs/session-doc-format.md` | Keep. Format spec referenced by `.claude/commands/session-end.md`. |

### Standards (follow everywhere)

**`pathlib`** — The template uses `pathlib.Path` exclusively for all filesystem operations. No `os.path` anywhere. Follow this convention in your project: use `Path` for construction, `/` for joining, `.read_text()` / `.write_text()` for I/O.

### Keep (universal utilities)

**`logger.py`** — Every project needs logging. Use the convenience function for quick setup:

```python
from myproject.utils.logger import get_logger

logger = get_logger("myapp")                          # Console-only
logger = get_logger("myapp", "logs/")                 # Console + file
logger = get_logger("myapp", datefmt="%H:%M:%S")      # Custom time format
```

Features: colored console output (auto-detects TTY), timezone-aware timestamps, date-stamped log files, duplicate handler prevention on re-import. Console-only mode (no `log_dir`) is ideal for scripts and notebooks. The class-based API `LoggerSetup.setup_logger()` is also available.

One caveat: the `Formatter.converter` assignment is a global mutation that affects all formatters in the process. If you set up two loggers with different timezones, the last one wins. Fine for most projects; document the constraint if your project runs multiple loggers concurrently.

### Evaluate (domain-dependent)

**`geo.py`** — Keep if your project involves geographic data. Pure stdlib, no deps, correct haversine and bearing formulas. Drop it if you're not doing geo work.

**`parallel.py`** — Keep if you need multiprocessing. Two patterns: producer-consumer for heterogeneous tasks, starmap for homogeneous batch work. Well-designed default worker counts. Drop it if your workload is single-threaded.

**`weights.py`** — Keep if you're doing multi-criteria decision analysis or ranking. Three weighting methods (SMARTER, rank reciprocal, rank sum) with tie handling. Requires `numpy` + `pandas` (`uv pip install --python .venv -e ".[weights]"`). Drop it if you're not doing MCDA work.

**`excel.py`** — Keep if you're generating Excel reports. Handles DataFrame-to-table formatting cleanly. Requires `pandas`, `openpyxl`, `xlsxwriter`. Drop it if you're not generating Excel files.

**`slack.py`** — Keep if you need Slack notifications. Thin wrapper: the whole module is 37 lines. Requires `slack-sdk`. Drop it if you're not posting to Slack.

**`database.py`** — Keep if you need PostgreSQL + JSONB storage. Fully synchronous implementation. Requires `psycopg`. Drop it if you're using a different database or ORM.

**`decision_science/`** (subpackage, not a module) — Keep if you're doing multi-criteria decision analysis, weighted scoring, or alternative ranking. A complete MAUT subpackage: 7 value functions, `MAUTScorer` with `from_yaml()`, sensitivity analysis (OAT, Monte Carlo, scenario comparison), visualization (radar, tornado, heatmap). Includes the `decision-scientist` agent (`.claude/agents/decision-scientist.md`) and the `decision-science` team template. Requires `numpy` (currently a required dep solely because of this subpackage) and `matplotlib` (optional for visualization).

To drop the subpackage cleanly:
1. `rm -rf src/<yourpkg>/decision_science/`
2. `rm tests/unit/test_value_functions.py tests/unit/test_scorer.py tests/unit/test_sensitivity.py tests/unit/test_visualization.py tests/unit/test_from_yaml_properties.py tests/integration/test_decision_science_e2e.py`
3. Remove `decision-science` from the `[project.optional-dependencies]` table in `pyproject.toml`, and remove `numpy` from the base `dependencies` list (it can move to the `weights` extra if you keep `weights.py`).
4. Delete `.claude/agents/decision-scientist.md`, `.claude/teams/decision-science.md`, and the corresponding rows in `.claude/README.md`. Then take both paths out of the two lists in `tests/unit/test_pcc_private_terms.py` that name them, or two of its tests fail.
5. Update CLAUDE.md's agent table to drop `decision-scientist`.

### Consider removing

**`math_utils.py`** — The module itself acknowledges that `math.comb()` is in the stdlib since Python 3.8 (the template requires 3.11). These implementations are kept "for educational reference." If you're not doing combinatorics work or teaching, this is dead weight. Remove the module and its tests.

### Pattern: How to remove a module

1. Delete `src/<yourpkg>/utils/the_module.py`
2. Delete `tests/unit/test_the_module.py` (if it exists)
3. Remove the corresponding optional dep group from `pyproject.toml` (if it exists only for that module)
4. Remove references from `CLAUDE.md`, `LANGUAGE.md`, `CONTEXT.md`, and `.env.example`

---

## 6. Defining Your Project

### Filling in `config/project.yaml`

Phase 1 is already marked complete: that's the template foundation. Define your actual phases starting with Phase 2:

```yaml
build_phases:
  phase_1:
    name: "Foundation"
    status: "complete"
    deliverable: "Project template with utility modules and dev workflow"
  phase_2:
    name: "Core Feature X"          # Be specific — name the thing
    status: "in_progress"
    deliverable: "Working X that does Y, with Z test coverage"
  phase_3:
    name: "Integration"             # Can be vague if it's far out
    status: "not_started"
    deliverable: "TBD"
```

Good deliverables are concrete and verifiable. Bad: "Backend complete." Good: "API endpoints for user auth, with pytest suite at >80% coverage."

### Defining design pillars

The template's three Pillars (Simplicity First, Shift-Left Testing, Config-Driven) are placeholders. They live in `CONTEXT.md` (Constraints section) and are tracked in `config/project.yaml` under `design_pillars:`. Replace them with your project's actual constraints when you fill in `CONTEXT.md` in Step 5 of the Day-1 checklist.

Format for each Pillar:
- **Principle**: One-sentence rule.
- **Why**: Why this matters for this project specifically.
- **In practice**: Concrete guidelines.
- **Violation example**: A real code smell that breaks this Pillar.

The violation example is the most important part. Without it, Pillars are aspirational. With it, they're a code review checklist.

Aim for 3–5 Pillars. More than 5 means you haven't prioritized. Pillars that survive code review are the ones whose violation examples are specific enough to apply at PR time.

(The template ships an unfilled stub at `docs/design/pillars.md` for projects that want a separate file. We recommend keeping Pillars in `CONTEXT.md` + `config/project.yaml` instead: fewer places to drift.)

### Setting up the task list

Run `/task add <description>` or edit `docs/tasks.md` directly. Structure for the initial list:

```markdown
## Focus

1. Write the first design doc, then the CI workflow.

## Active

- [ ] [P1] Write the first design doc for Feature X — owner: unassigned
- [ ] [P1] Add CI workflow (`.github/workflows/ci.yml`) — owner: unassigned
- [ ] [P2] Fill in LANGUAGE.md with project-specific terms — owner: unassigned

## Blocked

## Completed
```

P1 = do now, P2 = do soon, P3 = backlog. Assign when ownership is clear. Keep it honest: a task list with 40 open items is noise.

---

## 7. Your First Design Doc

Before writing code for your project's first feature, write a design doc. This doesn't need to be long; it needs to answer the questions that will otherwise be answered implicitly by whoever writes the first file.

Use this structure in `docs/design/FEATURE_NAME.md`:

---

### Problem Statement

_One paragraph. What problem exists? Who has it? What happens today without a solution?_

> Example: Research analysts manually compile weekly briefings from 12 data sources. The process takes 4 hours and produces inconsistent output because each analyst structures differently.

### Scope

**In scope**:
- [ ] Feature A
- [ ] Feature B
- [ ] Automated test suite for the above

**Out of scope**:
- Feature C (future phase)
- Feature D (separate system)

### Key Decisions to Make Before Coding

List the decisions that will shape the architecture. Don't leave these implicit.

| Decision | Options | Recommended | Rationale |
|---|---|---|---|
| Storage layer | SQLite / PostgreSQL / files | PostgreSQL | Need JSONB and concurrent writes |
| Sync vs async | sync / async | sync | No I/O concurrency needed in v1 |

### Architecture Sketch

```mermaid
flowchart LR
    A[Data Source] --> B[Ingest]
    B --> C[Store]
    C --> D[Transform]
    D --> E[Output]
```

### Success Criteria

How will you know when this phase is done?

- [ ] Feature A works end-to-end with real inputs
- [ ] Test coverage for new modules > 80%
- [ ] Pillars not violated (run `/pci`)

---

Writing this doc surfaces disagreements before they become bugs. If you can't fill it in, you don't understand the problem well enough to write the code.

**Design doc vs ADR**: the Key Decisions table in a design doc captures every decision you considered. An ADR (`docs/adr/NNNN-slug.md`) captures only decisions that pass the triple filter (hard to reverse, surprising without context, real trade-off). Most decisions from a design doc will NOT warrant an ADR; they belong in the design doc or in commit messages. Write the design doc first; write an ADR only if, on reflection, the decision satisfies all three filter conditions.

---

## 8. Configuration Deep Dive

### How config flows

```mermaid
flowchart TD
    A[config/project.yaml] -->|pyyaml| B[Python dict]
    C[.env] -->|python-dotenv| D[os.environ]
    B --> E[Your Code]
    D --> E
```

YAML is for structured config (phases, paths, thresholds, toggles). Environment variables are for secrets and deployment-specific values. They serve different purposes and never overlap.

### Reading config in Python

```python
import yaml
from pathlib import Path

config_path = Path(__file__).parent.parent.parent / "config" / "project.yaml"
with config_path.open() as f:
    config = yaml.safe_load(f)

# Access values
project_name = config["project"]["name"]
phase_status = config["build_phases"]["phase_2"]["status"]
```

### Reading env vars

```python
from dotenv import load_dotenv
import os

load_dotenv()  # Loads .env into os.environ
db_host = os.environ.get("DB_HOST", "localhost")
```

Call `load_dotenv()` once at your application's entry point, not in every module.

### Adding new config

Add to `config/project.yaml`:
```yaml
# Your new section
my_feature:
  max_retries: 3
  timeout_seconds: 30
  enabled: true
```

Then read it from Python. Don't add new YAML files: one config file keeps things findable. The `config/` directory growing to 10 files is a maintenance burden.

### Adding new optional dependencies

In `pyproject.toml`:
```toml
[project.optional-dependencies]
myfeature = [
    "some-package>=1.0",
]
# Update the "all" group:
all = [
    "myproject[dev,excel,slack,database,weights,decision-science,myfeature]",
]
```

Then document the install command in `CLAUDE.md`'s Quick Commands section.

### What .env.example should contain

Every key your code reads from `os.environ`, with a dummy value and a comment explaining what it is. This file is committed. The actual `.env` is never committed. Keep them in sync: if you add a new env var, add it to `.env.example` immediately.

---

## 9. Testing Strategy

### The discipline: test-first vertical-slice TDD

For every new behavior in `src/<yourpkg>/`, write the failing test first, then the minimum implementation that makes it pass, then move to the next slice. Do **not** write all tests first and then all implementation (the "horizontal slice"); the implementation gets shaped by what you *thought* the tests would need, not by what each test actually required. Rules and worked example: `.claude/skills/shift-left-testing/VERTICAL-SLICING.md`.

The PostToolUse audit hook (§4) fires after every `Write`/`Edit` to `src/<yourpkg>/**/*.py` and logs to `.claude/audits/shift-left-violations.log` when no test partner exists. The hook is evidence, not friction: it produces an audit trail without blocking your work. See `.claude/skills/shift-left-testing/ENFORCEMENT.md` for the full enforcement gradient.

### The pattern to follow

The template ships with unit and integration tests under `tests/`. Key patterns:

- Tests are in `tests/unit/` for unit tests, `tests/integration/` for integration tests
- Test file names match module names: `test_math_utils.py` tests `math_utils.py`
- Each function gets at least one happy-path test and one edge case
- No test should depend on network, filesystem, or execution order unless that's exactly what's being tested

### Handling optional dependencies in tests

For modules that require optional deps, gate with `pytest.importorskip`:

```python
# At the top of test_excel.py
pd = pytest.importorskip("pandas", reason="pandas required for excel tests")
openpyxl = pytest.importorskip("openpyxl", reason="openpyxl required for excel tests")

# Then write your tests normally
def test_excel_style_index():
    from myproject.utils.excel import excel_style_index
    assert excel_style_index(1, 1) == "A1"
    assert excel_style_index(1, 26) == "Z1"
    assert excel_style_index(1, 27) == "AA1"
```

This skips the entire test file gracefully when deps aren't installed, rather than failing.

### Priority order for new tests

Write tests in this order (easiest to hardest):

1. Pure functions with no side effects (geo.py, math_utils.py)
2. Functions with file I/O (logger.py; use `tmp_path` fixture)
3. Functions with external deps gated by importorskip (excel.py, weights.py)
4. Functions requiring mocks (slack.py with `unittest.mock.patch`)
5. Database / multiprocessing (database.py, parallel.py)

### Running with coverage

Coverage is configured in `pyproject.toml` under `[tool.coverage.run]` and `[tool.coverage.report]`:

```bash
pytest --cov                        # Coverage table with missing lines
pytest --cov --cov-report=html      # HTML report in htmlcov/
```

### Coverage target

The template ships at 53% coverage with a `fail_under = 50` threshold. Ratchet this up as you add tests: aim for 80%+ on modules you actively develop. Modules behind optional dependencies (excel, slack, database) will show 0% unless those extras are installed.

---

## 10. Dev Workflow Guide

### The session cadence

```mermaid
flowchart LR
    A[/session-start/] --> B[Work]
    B --> C[/pcc/]
    C --> D{PCC pass?}
    D -->|No| E[Fix issues]
    E --> C
    D -->|Yes, significant change| F[/pci/]
    D -->|Yes, small change| G[Commit]
    F --> G
    G --> H[/session-end/]
```

**session-start**: Load project config, review last session doc, check task list, verify tests pass, check for upstream doctrine updates. Don't skip: it takes 30 seconds and prevents you from working in the wrong context.

**session-end**: Git status review, PCC, commit with `[area]` tag, update tasks, write session doc per `docs/session-doc-format.md`. The session doc in `docs/sessions/YYYYMMDD_*.md` is your audit trail.

### Workflow Commands

| Command | Purpose | When to Use |
|---|---|---|
| `/session-start` | Load context, check health, review tasks | Start of every session |
| `/session-end` | Commit, update tasks, write session doc | End of every session |
| `/task` | Manage task list, escalate work items | Track and plan work |
| `/pcc` | Pre-Code Check — fast pass/fail checklist | Before every push |
| `/pci` | Pre-Code Inspection — context-aware review | Before merge/PR or when PCC passes but confidence is low |
| `/sitrep` | Narrative status report | When you or a teammate need rich context on current state |

### PCC vs PCI

| | PCC | PCI |
|---|---|---|
| **Speed** | Seconds | Minutes |
| **Checks** | Secrets, tests, debug artifacts, git state | All of PCC + type hints, docstrings, error handling, test coverage |
| **When** | Before every push | Before merge/PR, or when PCC passes but you want confidence |
| **Decision** | Pass/fail, no judgment | Context-aware findings with recommendations |

Run PCC always. Run PCI when the diff is large or touches core logic.

### Task escalation: when to promote

Don't over-plan. Start with a task. Promote only when complexity demands it.

| Situation | Level |
|---|---|
| Clear action, one session, 1–3 files | Task |
| Multi-step, needs pass/fail criteria | TCS |
| Multiple phases, design decisions, spans sessions | CONOP |
| Strategy decided, executing sequentially | OPORD |

The decision tree from `/task`:
```
Can I explain this in one sentence?      → Yes: Task
Do I need pass/fail criteria?            → Yes: TCS minimum
Are there design decisions to make?      → Yes: CONOP
Is the strategy decided, just execute?   → Yes: OPORD
```

Erring toward CONOP for anything uncertain is better than erring toward Task. A task that balloons into a 3-session effort without a plan is chaos.

### Agent usage

| Team size | When | Template |
|---|---|---|
| Solo | Config changes, small bug fixes | Just you |
| 2 agents | Bug fix with tests | `.claude/teams/bug-fix.md` |
| 3 agents | New utility module | `.claude/teams/feature-development.md` |
| Review | Code review pass | `.claude/teams/code-review.md` |
| Decision analysis | MAUT / MCDA work | `.claude/teams/decision-science.md` |

Read `.claude/README.md` before deploying a team. The key rule: every file has exactly one owner. If two agents need to touch the same file, restructure the task.

**Agent levels**: Level 0 agents (`proposer`, `code-reviewer`, `python-prototyper`, `test-runner`) are portable across all projects; do not modify them. Level 1 agents (`decision-scientist` ships with the template because the `decision_science/` subpackage ships with the template) are project-specific. Add your own Level 1 agents as your domain requires; drop the ones you don't use.

### Commit message conventions

Use `[area]` tags as defined in `.claude/commands/session-end.md`:

```
[util] Add retry logic to slack.py
[config] Add max_retries to project.yaml
[doc] Write initial design doc for feature X
[fix] Correct keep_index logic in update_excel_workbook
[test] Add tests for geo.py haversine and bearing
[infra] Add GitHub Actions CI workflow
```

---

## 11. Known Issues & First Fixes

Remaining gaps the next team inherits.

### Informational: No CI pipeline

No GitHub Actions workflow exists. Tests run locally but not on push or PR.

**Fix**: Add `.github/workflows/ci.yml` with pytest and coverage check. The audit hook (§4) operates only inside Claude Code sessions; CI is independent and catches commits made outside the harness.

### Informational: Optional-dep modules have 0% coverage

`database.py`, `excel.py`, `parallel.py`, `slack.py`, and `weights.py` have no test coverage because their dependencies aren't in the base install. If you keep any of these modules, add tests gated with `pytest.importorskip`.

### Informational: README and CHANGELOG are template stubs

The README's block leaves a one-line `README.md` and an empty `CHANGELOG.md`. Write the README on Day 1.

---

## 12. Common Pitfalls

**Keeping modules you don't need.** Dead code accumulates debt. If your project isn't doing geo work, delete `geo.py` on Day 1. Removing it later is harder.

**Trusting an empty audit log.** The hook exits 0 when `jq` is missing, when it is not executable, and when a file is out of scope, so silence proves nothing. Edit a source file that has no test and run `tail -5 .claude/audits/shift-left-violations.log`; a fresh `MISSING_TEST` line is the proof.

**Forgetting `chmod +x` on the hook script.** Windows clones and repos with `git config core.fileMode false` lose the executable bit. `test -x .claude/hooks/post-tool-shift-left-audit.sh || chmod +x .claude/hooks/post-tool-shift-left-audit.sh` is safe to run any time.

**Not installing `jq`.** The audit hook requires it. The script exits silently if `jq` is missing rather than crashing: an empty audit log and no error.

**Editing `.claude/settings.json` instead of `.claude/settings.local.json` for personal overrides.** The team-wide file is checked in. Personal overrides (disabling the hook for local debugging, custom env vars) belong in the local file, which is gitignored.

**Leaving `CONTEXT.md` or `LANGUAGE.md` with `utils` content.** Every agent you deploy reads `CONTEXT.md` to orient. If it still describes the template's missions and downstream consumers, your agents operate with the wrong model of what the project is. Fill both in as part of Day-1 cleanup, not "eventually."

**Writing a new ADR without applying the triple filter.** An ADR is for decisions that are (1) hard to reverse, (2) surprising without context, AND (3) the result of a real trade-off. All three. If any one fails, document elsewhere (commit message, session doc, design doc). The `recording-architecture-decisions` skill will refuse the request if the filter fails.

**Not writing the first design doc.** The impulse to jump straight into code is strong when you have a working scaffold. Resist it. Thirty minutes writing the problem statement and scope catches half the architecture mistakes before they're written.

**Skipping session-start.** It feels like overhead until the session where you spend 20 minutes re-orienting because you forgot what was done last time.

**Letting the task list grow unchecked.** A task list with 40 items is not a task list; it's a guilt log. Keep active tasks under 10. Promote complex work to plans. Archive stale tasks.

**Running PCI instead of PCC for small changes.** PCC is cheap. Run it on every push. Save PCI for big diffs and pre-merge reviews.

**Treating Pillars as aspirational rather than enforceable.** Pillars only work if PCI checks against them and code review flags violations. If your Pillar says "every new component includes tests" and a PR adds 200 lines with zero tests, that's a violation, not a missed ideal.

**Not updating `.env.example` when adding new secrets.** Future team members will be missing env vars with no indication of what's needed. `.env.example` is documentation. Keep it current.
