"""A shared command or agent reads the repo's own notes, so a repo adds to it without a copy.

A copy drifts and hides the shared file. `.claude/project/<name>.md` holds what is
true of one repo only, and each shipped command and agent says to read its own.
"""

import re
from pathlib import Path

import pytest

from tests.shipped import ROOT, plugin

NOTED = plugin()["commands"] + plugin()["agents"]


@pytest.mark.parametrize("path", NOTED, ids=[Path(p).stem for p in NOTED])
def test_it_reads_the_notes_named_after_it(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    line = (
        f"**Project notes**: if `.claude/project/{Path(path).stem}.md` exists, read it before you start. "
        "It adds to what follows, and where the two differ it wins."
    )
    assert text.count(line) == 1
    assert set(re.findall(r"\.claude/project/([\w-]+)\.md", text)) == {Path(path).stem}  # and no other's


@pytest.mark.parametrize("path", NOTED, ids=[Path(p).stem for p in NOTED])
def test_the_notes_come_before_the_first_step(path):
    body = (ROOT / path).read_text(encoding="utf-8").split("\n---\n", 1)[1]
    assert body.index("**Project notes**") < body.index("\n## ")
