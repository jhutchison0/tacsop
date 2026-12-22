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

## Quick Commands

```bash
.venv/bin/pytest               # all tests
.venv/bin/pytest -k test_name  # matching tests
.venv/bin/pytest -x            # stop at the first failure
```

Session commands: `/sop:session-start`, `/sop:session-end`, `/sop:task`, `/sop:sitrep`, `/sop:pcc`, `/sop:pci`.

## Config Workflow

`config/project.yaml` is the source of truth for identity, phases, and paths. Python reads the YAML directly. API keys live in `.env`, which is never committed; `.env.example` names them.

## House Style

The `sop` plugin supplies the house style at session start, along with the skills, commands, agents, and hooks. This repo holds no copy of them. Write here only what is true of this project.

```bash
claude plugin marketplace update tacsop
claude plugin update sop@tacsop --scope project
```
