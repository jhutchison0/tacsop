# myproject

One sentence: what this does and for whom.

## Setup

```bash
uv venv --managed-python --python 3.12
uv pip install --python .venv -e ".[dev]"
.venv/bin/pytest
```

The Claude Code workflow comes from the `sop` plugin, which a machine installs once: https://github.com/jhutchison0/tacsop#set-up-a-machine.

Then run `claude` here once and choose "Yes, I trust this folder". Until you do, Claude ignores this repo's read permission, and a `claude -p` run in its default mode cannot open a skill's extra files.

