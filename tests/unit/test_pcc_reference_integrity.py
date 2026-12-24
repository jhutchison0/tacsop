"""Tests for /pcc check 5's file pass, run as shipped.

The bash block is extracted from .claude/commands/pcc.md and run in a scratch tree,
so a test measures the text a reader copies, not a paraphrase of it.
"""

import re
import subprocess
from pathlib import Path

PCC = Path(__file__).resolve().parents[2] / ".claude" / "commands" / "pcc.md"


def _file_pass() -> str:
    text = PCC.read_text(encoding="utf-8")
    section = re.search(r"^### 5\. Reference Integrity.*?(?=^### |^## )", text, re.S | re.M)
    return re.findall(r"^```bash\n(.*?)^```$", section.group(0), re.S | re.M)[0]


def _run(tmp_path: Path, tasks: str) -> str:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "tasks.md").write_text(tasks)
    result = subprocess.run(
        ["bash", "-c", _file_pass()], cwd=tmp_path, capture_output=True, text=True
    )
    return result.stdout


def test_a_missing_path_in_the_focus_section_is_reported(tmp_path):
    # The Focus section sits above Active and is the first thing an agent reads.
    tasks = "# Task Tracker\n\n## Focus\n\n1. Read `docs/absent.md` first.\n\n## Active\n\n## Completed\n"
    assert _run(tmp_path, tasks) == "MISSING: docs/absent.md\n"


def test_a_missing_path_in_the_active_section_is_reported(tmp_path):
    tasks = "# Task Tracker\n\n## Active\n\n- [ ] Fix `docs/absent.md`.\n\n## Completed\n"
    assert _run(tmp_path, tasks) == "MISSING: docs/absent.md\n"


def test_the_completed_section_is_not_scanned(tmp_path):
    # Completed lines are records; a file they name may be gone by design.
    tasks = "# Task Tracker\n\n## Active\n\n## Completed\n\n- [x] Removed `docs/gone.md`.\n"
    assert _run(tmp_path, tasks) == ""


def test_a_missing_path_in_the_parked_list_is_reported(tmp_path):
    # Parked items are open work kept out of the list every session reads.
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "tasks-parked.md").write_text("# Parked Tasks\n\n- [ ] [P3] Fix `docs/absent.md`.\n")
    (tmp_path / "docs" / "tasks.md").write_text("# Task Tracker\n\n## Active\n\n## Completed\n")
    result = subprocess.run(["bash", "-c", _file_pass()], cwd=tmp_path, capture_output=True, text=True)
    assert result.stdout == "MISSING: docs/absent.md\n"


def _tracked(repo: Path, *names: str) -> None:
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    for name in names:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)


def _check(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", _file_pass()], cwd=repo, capture_output=True, text=True)


def test_a_repos_own_top_folders_are_checked_and_read_whole(tmp_path):
    # Without `blender` in the list, scripts/render.py was read out of the longer path and reported.
    _tracked(tmp_path, "blender/scripts/render.py", ".dot.d/a.md")
    (tmp_path / "CLAUDE.md").write_text("Run `blender/scripts/render.py`, then `blender/gone.py`. Not `adotxd/a.md`, "
        "`my-docs/x.md`, or https://example.com/docs/x.md.\n")
    assert _check(tmp_path).stdout == "MISSING: blender/gone.py\n"


def test_the_project_notes_are_a_living_doc(tmp_path):
    _tracked(tmp_path, "docs/a.md")
    notes = tmp_path / ".claude" / "project" / "pcc.md"
    notes.parent.mkdir(parents=True)
    notes.write_text("Read `docs/absent.md`.\n")
    assert _check(tmp_path).stdout == "MISSING: docs/absent.md\n"


def test_a_plugin_path_is_not_a_repo_path(tmp_path):
    _tracked(tmp_path, "docs/a.md")
    (tmp_path / "CLAUDE.md").write_text("The plugin's `${CLAUDE_PLUGIN_ROOT}/docs/session-doc-format.md`.\n")
    assert _check(tmp_path).stdout == ""


def test_a_repo_with_no_task_list_prints_no_error(tmp_path):
    _tracked(tmp_path, "docs/a.md")
    assert (_check(tmp_path).stdout, _check(tmp_path).stderr) == ("", "")


def test_a_dead_link_that_climbs_is_reported(tmp_path):
    # .claude/README.md and docs/tasks.md write ../docs/... links.
    _tracked(tmp_path, "docs/a.md")
    (tmp_path / "CLAUDE.md").write_text("[a](../docs/a.md), [b](../docs/gone.md), [c](./docs/lost.md)\n")
    assert _check(tmp_path).stdout == "MISSING: docs/gone.md\nMISSING: docs/lost.md\n"


def test_no_check_leans_on_what_only_bash_does():
    """In zsh a pattern that matches no file stops the command, and an unquoted variable is one word."""
    text = PCC.read_text(encoding="utf-8")
    assert ".claude/project/*.md" not in text
    assert "in $revs" not in text and "--cached $revs" not in text
