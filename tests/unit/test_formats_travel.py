"""The format documents travel in the plugin, so a repo needs no copy of them.

Copies of these four drifted in every repo that held them. A command or skill
names the repo's own copy first, which serves this hub, then the plugin's.
"""

import re

import pytest

from tests.shipped import ROOT, shipped_files

READERS = [
    (".claude/commands/session-end.md", "docs/session-doc-format.md"),
    (".claude/commands/task.md", "docs/plans/CONOP-FORMAT.md"),
    (".claude/commands/task.md", "docs/plans/OPORD-FORMAT.md"),
    (".claude/skills/recording-architecture-decisions/SKILL.md", "docs/adr/ADR-FORMAT.md"),
]


@pytest.mark.parametrize("reader,document", READERS)
def test_the_reader_falls_back_to_the_plugins_copy(reader, document):
    assert ROOT / reader in shipped_files()
    assert (ROOT / document).is_file()
    text = (ROOT / reader).read_text(encoding="utf-8")
    assert f"`{document}` in this repo if it exists, else `${{CLAUDE_PLUGIN_ROOT}}/{document}`" in text


def test_no_shipped_text_reads_a_plugin_path_that_is_not_there():
    for path in shipped_files():
        for name in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]*\w)", path.read_text(encoding="utf-8")):
            assert (ROOT / name).exists(), f"{path.name} names {name}"
