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

The session commands, shared agents, skills, audit hook and house style come from the `sop` plugin. A machine installs it once and it updates itself; `.claude/settings.json` here only turns it on. If this session lists no `sop:` commands or skills, this machine is not set up: say so in your first reply, and point to https://github.com/jhutchison0/tacsop#set-up-a-machine.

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

The `sop` plugin sends the house style at session start. This repo holds no copy of it. Write here only what is true of this project.
