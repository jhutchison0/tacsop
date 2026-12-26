# tacsop

**TACSOP** (*Tactical Standing Operating Procedure*): the document through which a headquarters publishes the standing procedures its units operate by, and from which each unit derives its own local SOP.

Here: a Python project template and upstream doctrine hub for Claude Code agent workflows. It is the doctrinal foundation for agents and teams to operate together, and for task escalation. (Renamed from `utils` 2026-07-17; see [ADR-0002](docs/adr/0002-rename-repository-to-tacsop.md).)

This repo serves two purposes:

1. **Doctrine hub**: the shared commands, agents, skills, hooks, and house style live here, and other repos draw them through one Claude Code plugin, `sop`.
2. **Template**: the starting point for a new Python project, with tested utilities and a decision science package.

## What's Included

| Category | Contents |
|----------|----------|
| **Utilities** | Logging (colored, timezone-aware), geo (haversine, bearing), Excel tables, Slack webhooks, PostgreSQL/JSONB, multiprocessing patterns, SMARTER weights |
| **Decision Science** | MAUT scorer with 7 value functions, sensitivity analysis (OAT, Monte Carlo), visualization (radar, tornado, heatmap) — all config-driven via YAML |
| **Agent Workflow** | Agents in `.claude/agents/` (roster in `.claude/README.md`), team templates, session commands (`/session-start`, `/session-end`, `/pcc`, `/pci`, `/task`) |
| **Testing** | pytest suites with pytest-cov configured; `.venv/bin/pytest --cov` measures the count and the coverage |

## Set Up a Machine

Once per machine, for every repo on it. You need `jq`.

```bash
git clone https://github.com/jhutchison0/tacsop
bash tacsop/scripts/setup_machine.sh
```

The script installs the `sop` plugin once, following the `stable` branch, and turns on its background update. The plugin stays off until a repo's `.claude/settings.json` says `"enabledPlugins": {"sop@tacsop": true}`. It also removes installs made inside single repos. Run it again at any time.

It adds rules to your own `~/.claude/settings.json` that make Claude ask before `git clean`, `mc rm`, and `uv cache clean`, which delete what git cannot bring back. They hold in every repo, over that repo's own permissions. A `claude -p` run cannot ask, so it is refused those commands.

An update arrives within about ten minutes of a session's first message, and the next session uses it. To take one now:

```bash
claude plugin marketplace update tacsop && claude plugin update sop@tacsop --scope user
```

To undo the setup, run the two commands below, then delete the rules you do not want under `permissions.ask` in that file; `settings.json.before-sop` beside it shows what was there. Every repo that relies on the plugin then has no `sop` commands on this machine.

```bash
claude plugin uninstall sop@tacsop --scope user
claude plugin marketplace remove tacsop --scope user
```

## Start a New Repo

```bash
git clone https://github.com/jhutchison0/tacsop
python3 tacsop/scripts/new_repo.py my-new-tool
```

This writes a small repo that takes its whole workflow from the plugin and holds no copy of it, then prints the commands to run next.

## Line of Effort 1: Copy the Whole Template

Use this instead when you want every utility and the decision science package. It copies the workflow files too, so they will drift from this hub; `scripts/migrate_to_plugin.py` moves such a repo to the plugin later.

Paste this block into bash or zsh, with your project's name on the first line. Use letters, digits, and underscores; start with a letter and end with a letter or a digit. The block clones the template, renames the package, clears this repo's own records, makes the first commit, and ends with a green suite. If the clone fails or the folder exists, it stops there and touches nothing.

```bash
NEW=my_new_project
[[ "$NEW" =~ ^[A-Za-z][A-Za-z0-9_]*[A-Za-z0-9]$ ]] && git clone https://github.com/jhutchison0/tacsop "$NEW" && cd "$NEW" && (
set -e
rm -rf .git
mv src/myproject "src/$NEW"
rm -r notebooks tests/unit/test_notebooks.py tests/unit/test_case_notebooks.py \
  tests/unit/test_notebook_module_port.py tests/unit/test_case_notebook_module_port.py \
  tests/integration/test_new_repo_block.py
grep -rlE 'tests\.shipped|new_repo|migrate_to_plugin' tests --include='*.py' | xargs rm
rm -r .claude-plugin scripts/new_repo.py scripts/migrate_to_plugin.py scripts/owed.sh scripts/setup_machine.sh scripts/seed tests/shipped.py
rm docs/sessions/*.md docs/reviews/*.md docs/tasks-parked.md docs/tasks-completed.md
find docs/plans -name '*.md' ! -name '*-FORMAT.md' -delete
echo "# $NEW" > README.md
echo '# Changelog' > CHANGELOG.md
printf '%s\n\n' '# Task Tracker' '## Focus' '1. Write the first design doc.' \
  '## Active' '## Blocked' '## Completed' > docs/tasks.md
sed -i.bak '/^| G[0-9]/d' docs/gaps.md
echo "| G1 | Whether the suite passes on any machine but this one. | A CI run, or the suite on a second machine. | Whether a green suite here can stand for the project. | $(date +%F) | open |" >> docs/gaps.md
grep -rIl myproject . | xargs sed -i.bak "s/myproject/$NEW/g"
find . -name '*.bak' -delete
git init -q -b main .
git add .
git commit -qm "[infra] Start from the tacsop template"
uv venv --managed-python --python 3.12
uv pip install --python .venv -e ".[dev]"
.venv/bin/pytest -q
)
```

You need [uv](https://docs.astral.sh/uv/). If the install fails, the repo is already committed: run the last three commands again, with `uv venv --clear`.

A green suite means the package installs and imports by its new name. These files still describe this repo: `CLAUDE.md`, `CONTEXT.md`, `LANGUAGE.md`, and the `machines:` and `propagation:` blocks in `config/project.yaml`. **[From Template to Project](docs/design/from_template_to_project.md)** covers those, which modules to drop, and which files only a doctrine hub needs.

## Line of Effort 2: Keep Other Repos Current

Work lands on `main`, and no other repo sees it. A release moves the `stable` branch up to a commit on `main`; every machine follows `stable` and updates itself. What a plugin cannot change, `/sop:session-start` prints as an `OWED` line in the repo that owes it. To move a repo from copies to the plugin:

```bash
.venv/bin/python scripts/migrate_to_plugin.py <repo>    # shows the plan; --write applies it
```

[docs/propagation-protocol.md](docs/propagation-protocol.md) has the rules, with the release and undo commands.

## Project Structure

```
tacsop/
├── src/myproject/
│   ├── utils/              # Reusable utility modules
│   │   ├── logger.py       # get_logger() — colored, timezone-aware, console or file
│   │   ├── geo.py          # Haversine distance and bearing
│   │   ├── excel.py        # DataFrame-to-Excel tables
│   │   ├── parallel.py     # Multiprocessing patterns
│   │   ├── slack.py        # Slack webhook posting
│   │   ├── database.py     # Synchronous PostgreSQL with JSONB
│   │   ├── weights.py      # SMARTER/reciprocal/rank-sum weights
│   │   └── math_utils.py   # Combinatorics
│   └── decision_science/   # MAUT/MCDA subpackage
│       ├── scorer.py       # MAUTScorer with from_yaml()
│       ├── value_functions.py
│       ├── sensitivity.py
│       └── visualization.py
├── notebooks/              # Tours and case notebooks, run by the suite over committed fixtures
├── .claude/                # Agent definitions, teams, commands, skills
├── scripts/                # Start a repo, move one to the plugin, split a task list, what a repo owes
├── config/project.yaml     # Project identity, phases, machines
├── tests/                  # pytest suites
├── docs/
│   ├── design/             # Pillars, roadmap, template guide
│   ├── sessions/           # Session documentation
│   ├── plans/              # CONOPs and OPORDs
│   └── propagation-protocol.md  # How doctrine reaches the other repos
└── pyproject.toml          # Packaging, deps, coverage config
```

## Take the Tour

`notebooks/tour_from_a_model_to_a_ranking.ipynb` walks the decision science package from a YAML model to a ranking and three figures, over invented data in `tests/fixtures/tour/`. It ends with a cell to change, a cell that breaks on purpose, and a cell for your own model. `notebooks/cases_how_a_ranking_goes_wrong.ipynb` goes deeper: four places where the obvious rule gives a different answer, each run beside the package's rule. The case notebook is a draft feature, reviewed and still changing: see `docs/reviews/20261117_hub_case_notebook_review.md` and `docs/reviews/20261117_hub_case_notebook_maut_audit.md`.

```bash
uv pip install --python .venv -e ".[decision-science,notebook]"
```

Then open the notebook and pick `.venv` as the kernel. The test suite runs every cell (`tests/unit/test_notebooks.py`) and refuses a notebook committed with outputs.

## Quick Start (Development)

```bash
source .venv/bin/activate
pytest                     # Run all tests
pytest --cov               # With coverage report
pytest -k test_name        # Run specific tests
```

## Standards

- **pathlib everywhere** — No `os.path`. Use `Path` for all filesystem operations.
- **Shift-left testing** — Tests ship alongside code, not as an afterthought.
- **Config-driven** — `config/project.yaml` is the source of truth. YAML for structure, `.env` for secrets.

## License

Apache-2.0. See [LICENSE](LICENSE) for details.
