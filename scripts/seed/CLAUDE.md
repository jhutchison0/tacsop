# CLAUDE.md

Guidance for Claude Code in this repository.

## Setup

This project uses [uv](https://docs.astral.sh/uv/). Run every command in the venv.

```bash
uv venv --managed-python --python 3.12
uv pip install --python .venv -e ".[dev]"
cp .env.example .env    # then add your keys
```

A venv from uv has no pip. Name the target on every install: `uv pip install --python .venv <package>`.

Then install the `sop` plugin, once in each clone. `.claude/settings.json` turns it on and does not install it. Its hooks need `jq`.

```bash
claude plugin marketplace add jhutchison0/tacsop --scope project
claude plugin install sop@tacsop --scope project
```

Then run `claude` here once and choose "Yes, I trust this folder". Until you do, Claude ignores this repo's read permission, and a `claude -p` run in its default mode cannot open a skill's extra files.

## Quick Commands

```bash
.venv/bin/pytest               # all tests
.venv/bin/pytest -k test_name  # matching tests
.venv/bin/pytest -x            # stop at the first failure
```

Session commands: `/sop:session-start`, `/sop:session-end`, `/sop:task`, `/sop:sitrep`, `/sop:pcc`, `/sop:pci`.

## Where Things Are

- `docs/design/pillars.md`: the design principles a change is judged by. Tests come first.
- `docs/tasks.md`: the task list, with the next steps under Focus.
- `docs/gaps.md`: what nobody can see yet, and the decision each gap blocks.
- `CONTEXT.md` and `LANGUAGE.md`: what this project is, and what its words mean.

## Config Workflow

`config/project.yaml` is the source of truth for identity, phases, and paths. Python reads the YAML directly. API keys live in `.env`, which is never committed; `.env.example` names them.

## House Style

Once installed, the `sop` plugin sends the house style at session start and supplies the skills, commands, agents, and hooks. This repo holds no copy of them. Write here only what is true of this project.

To bring the plugin up to date:

```bash
claude plugin marketplace update tacsop
claude plugin update sop@tacsop --scope project
```
