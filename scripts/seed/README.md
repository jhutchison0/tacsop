# myproject

One sentence: what this does and for whom.

## Setup

```bash
uv venv --managed-python --python 3.12
uv pip install --python .venv -e ".[dev]"
.venv/bin/pytest
```

The Claude Code workflow comes from the `sop` plugin. Install it once in each clone; its hooks need `jq`.

```bash
claude plugin marketplace add jhutchison0/tacsop --scope project
claude plugin install sop@tacsop --scope project
```

[CLAUDE.md](CLAUDE.md) says how to update it.
