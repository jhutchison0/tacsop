"""Tests for scripts/split_tasks.py, which splits a repo's docs/tasks.md."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "split_tasks.py"
_spec = importlib.util.spec_from_file_location("split_tasks", SCRIPT)
split_tasks = importlib.util.module_from_spec(_spec)
sys.modules["split_tasks"] = split_tasks
_spec.loader.exec_module(split_tasks)


def split(text: str):
    return split_tasks.split_tasks(text)


def test_finished_item_moves_under_its_origin():
    out = split("# T\n\n## Active\n\n- [x] done one\n- [ ] [P1] open one\n")
    assert out.completed == "## From Active\n\n- [x] done one\n"
    assert "done one" not in out.tasks
    assert "- [ ] [P1] open one\n" in out.tasks
    assert out.n_completed == 1


def test_item_takes_its_continuation_lines_with_it():
    item = (
        "- [x] done\n  wrapped\n\n  - nested\n  - [ ] [P3] open child\n\n"
        "      code\n  | a | b |\n"
    )
    out = split(f"## Active\n\n{item}- [ ] [P1] next\nloose text\n")
    assert out.completed == f"## From Active\n\n{item}"
    assert out.tasks.startswith("## Active\n\n- [ ] [P1] next\nloose text\n")


def test_open_p3_items_are_parked_in_every_spelling():
    parked = "- [ ] [P3] a\n- [ ] **[P3]** b\n- [ ] P3: c\n"
    stays = "- [ ] [P1] d mentions P3\n  - [ ] [P3] nested\n"
    out = split(f"## Active\n\n{parked}{stays}")
    assert out.parked == f"## From Active\n\n{parked}"
    assert out.tasks.startswith(f"## Active\n\n{stays}")
    assert (out.n_parked, out.n_completed) == (3, 0)
    assert out.completed == ""


def test_groups_name_the_section_and_subsection():
    out = split(
        "## Active\n\n### Tooling\n\n- [x] a\n- [ ] [P1] keep\n\n"
        "### Debt\n\n- [x] b\n- [ ] [P1] keep\n\n## Blocked\n\n- [x] c\n"
    )
    assert out.completed == (
        "## From Active / Tooling\n\n- [x] a\n\n"
        "## From Active / Debt\n\n- [x] b\n\n"
        "## From Blocked\n\n- [x] c\n"
    )


def test_items_above_any_section_are_named_too():
    out = split("# T\n\n- [x] early\n")
    assert out.completed == "## From the top of tasks.md\n\n- [x] early\n"


def test_completed_section_moves_whole_under_its_own_heading():
    body = (
        "## Completed (recent)\n\nA note.\n\n- [x] a\n- plain\n\n"
        "### Old batch\n\n| t | u |\n|---|---|\n\n- [ ] [P3] stray\n"
    )
    out = split(f"## Active\n\n- [ ] [P1] keep\n\n{body}\n## Ledger\n\ntext\n")
    assert out.completed == body
    assert out.parked == ""
    assert out.n_completed == 3  # every top-level bullet moved
    assert "## Ledger\n\ntext\n" in out.tasks
    assert "A note." not in out.tasks


POINTERS = (
    "## Parked\n\nOpen P3 items are in `docs/tasks-parked.md`.\n\n"
    "## Completed\n\nCompleted items are in `docs/tasks-completed.md`.\n"
)


def test_pointer_sections_go_at_the_end():
    out = split("## Active\n\n- [x] a\n- [ ] [P3] b\n- [ ] [P1] c\n")
    assert out.tasks == f"## Active\n\n- [ ] [P1] c\n\n{POINTERS}"


def test_a_second_pass_moves_nothing():
    first = split("## Active\n\n- [x] a\n- [ ] [P3] b\n\n## Completed\n\n- [x] c\n")
    again = split(first.tasks)
    assert (again.tasks, again.parked, again.completed) == (first.tasks, "", "")


def test_an_existing_pointer_section_takes_later_items_without_doubling():
    out = split(f"## Active\n\n- [ ] [P3] b\n\n{POINTERS}- [x] ticked in place\n")
    assert out.tasks == f"## Active\n\n{POINTERS}"
    assert out.completed == "## From Completed\n\n- [x] ticked in place\n"


def test_an_existing_parked_section_gets_the_sentence():
    out = split("## Parked\n\nWaiting on a part.\n\n## Active\n\n- [ ] [P3] b\n")
    assert out.tasks.count("## Parked") == 1
    assert out.tasks.startswith(
        "## Parked\n\nOpen P3 items are in `docs/tasks-parked.md`.\n\nWaiting"
    )


def test_only_an_emptied_subsection_heading_is_dropped():
    out = split(
        "## Active\n\n### Gone\n\n- [x] a\n\n### Prose\n\nWhy.\n\n- [x] b\n\n"
        "### Already empty\n\n## Blocked\n\n- [ ] [P3] c\n"
    )
    assert out.tasks.startswith(
        "## Active\n\n### Prose\n\nWhy.\n\n### Already empty\n\n## Blocked\n"
    )
    assert out.dropped == ["### Gone\n"]


def test_a_code_fence_is_opaque():
    fence = "```md\n## Completed\n- [x] example\n- [ ] [P3] example\n```\n"
    text = f"## Active\n\n{fence}\n- [ ] [P1] keep\n"
    assert split(text).tasks == text


def test_a_fence_inside_an_item_moves_with_it_even_when_unindented_within():
    item = "- [x] a\n\n  ```\nflush left\n- not an item\n  ```\n  after\n"
    out = split(f"## Active\n\n{item}\n## Completed\n\n~~~\n## no\n~~~\n- [x] z\n")
    assert out.completed == (
        f"## From Active\n\n{item}\n## Completed\n\n~~~\n## no\n~~~\n- [x] z\n"
    )
    assert out.n_completed == 2


def test_crlf_and_trailing_spaces_survive():
    text = "## Active\r\n\r\n- [x] a  \r\n- [ ] [P1] b \r\n- [ ] [P3] last"
    out = split(text)
    assert out.completed == "## From Active\r\n\r\n- [x] a  \r\n"
    assert out.parked == "## From Active\r\n\r\n- [ ] [P3] last\r\n"
    for part in (out.tasks, out.parked, out.completed):
        assert "\n" not in part.replace("\r\n", "")
    assert "- [ ] [P1] b \r\n" in out.tasks


def make_repo(tmp_path: Path, text: str, **targets: str) -> Path:
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "tasks.md").write_bytes(text.encode())
    for name, content in targets.items():
        (docs / f"tasks-{name}.md").write_bytes(content.encode())
    return tmp_path


def read(repo: Path, name: str) -> str:
    return (repo / "docs" / name).read_bytes().decode()


def snapshot(repo: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in (repo / "docs").iterdir()}


TASKS = "# T\n\n## Active\n\n- [x] a\n- [ ] [P3] b\n- [ ] [P1] c\n"


def test_command_writes_three_files_and_reports(tmp_path, capsys):
    repo = make_repo(tmp_path, TASKS)
    assert split_tasks.main([str(repo), "--write"]) == 0
    assert read(repo, "tasks-completed.md").startswith("# Completed Tasks\n\n")
    assert read(repo, "tasks-completed.md").endswith("\n## From Active\n\n- [x] a\n")
    assert read(repo, "tasks-parked.md").startswith("# Parked Tasks\n\n")
    assert read(repo, "tasks-parked.md").endswith("\n## From Active\n\n- [ ] [P3] b\n")
    assert read(repo, "tasks.md") == split(TASKS).tasks
    report = capsys.readouterr().out
    assert f"docs/tasks.md: {len(TASKS)} -> " in report
    assert "docs/tasks-parked.md: 0 -> " in report
    assert "1 parked" in report and "1 completed" in report


def test_existing_targets_are_appended_to(tmp_path):
    repo = make_repo(tmp_path, TASKS, completed="# Done\n\n- [x] older")
    assert split_tasks.main([str(repo), "--write"]) == 0
    assert read(repo, "tasks-completed.md") == (
        "# Done\n\n- [x] older\n\n## From Active\n\n- [x] a\n"
    )


def test_nothing_to_move_writes_nothing(tmp_path, capsys):
    repo = make_repo(tmp_path, "## Active\n\n- [ ] [P1] c")
    before = snapshot(repo)
    assert split_tasks.main([str(repo), "--write"]) == 0
    assert snapshot(repo) == before
    assert "0 parked, 0 completed" in capsys.readouterr().out


def test_second_run_changes_nothing(tmp_path):
    repo = make_repo(tmp_path, TASKS)
    split_tasks.main([str(repo), "--write"])
    before = snapshot(repo)
    split_tasks.main([str(repo), "--write"])
    assert snapshot(repo) == before


def test_missing_tasks_file_is_said_and_exits_zero(tmp_path, capsys):
    assert split_tasks.main([str(tmp_path)]) == 0
    assert "no docs/tasks.md" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_without_write_it_shows_the_moves_and_writes_nothing(tmp_path, capsys):
    repo = make_repo(tmp_path, TASKS)
    before = snapshot(repo)
    assert split_tasks.main([str(repo)]) == 0
    assert snapshot(repo) == before
    report = capsys.readouterr().out
    assert "- [x] a" in report and "- [ ] [P3] b" in report
    assert "1 parked, 1 completed" in report


def test_a_lost_line_stops_every_write(tmp_path, capsys, monkeypatch):
    repo = make_repo(tmp_path, TASKS)
    before = snapshot(repo)
    real = split_tasks.split_tasks
    monkeypatch.setattr(
        split_tasks, "split_tasks", lambda text: real(text)._replace(parked="")
    )
    assert split_tasks.main([str(repo), "--write"]) == 1
    assert snapshot(repo) == before
    assert "- [ ] [P3] b" in capsys.readouterr().err


def test_an_empty_completed_section_is_nothing_to_move(tmp_path):
    repo = make_repo(tmp_path, "## Active\n\n- [ ] [P1] c\n\n## Completed\n")
    before = snapshot(repo)
    split_tasks.main([str(repo), "--write"])
    assert snapshot(repo) == before


def test_two_completed_sections_stay_apart():
    out = split("## Completed (recent)\n\n- [x] a\n\n## Completed\n\n- [x] b\n")
    assert (
        out.completed == "## Completed (recent)\n\n- [x] a\n\n## Completed\n\n- [x] b\n"
    )


def test_a_rule_between_sections_stays_in_tasks():
    out = split("## Completed\n\n- [x] a\n\n---\n\n## Ledger\n\ntext\n")
    assert out.completed == "## Completed\n\n- [x] a\n"
    assert out.tasks.startswith("---\n\n## Ledger\n")


def test_a_rule_does_not_hold_an_emptied_subsection_heading():
    out = split("## Active\n\n### Tooling\n\n- [x] a\n\n---\n\n## Blocked\n")
    assert out.tasks.startswith("## Active\n\n---\n\n## Blocked\n")


def test_a_multi_line_comment_is_opaque():
    text = (
        "## Active\n\n<!-- example\n## Completed\n- [x] done\n- [ ] [P3] later\n-->\n"
    )
    assert split(text).tasks == text


def test_a_comment_marker_in_a_code_span_opens_nothing():
    out = split(
        "## Active\n\n- [ ] [P1] strip `<!--`\n- [x] a\n- [ ] [P1] see --> here\n"
    )
    assert out.n_completed == 1


@pytest.mark.parametrize("flags", [[], ["--write"]])
def test_an_open_item_sent_to_the_completed_file_is_named(tmp_path, capsys, flags):
    text = (
        "## Active\n\n- [x] parent\n  - [ ] [P1] child\n\n"
        "## Completed\n\n- [ ] stray\n\n```\n- [ ] example\n```\n"
    )
    repo = make_repo(tmp_path, text)
    split_tasks.main([str(repo), *flags])
    named = [
        line
        for line in capsys.readouterr().out.splitlines()
        if line.startswith("open item moved: ")
    ]
    assert named == [
        "open item moved: - [ ] [P1] child",
        "open item moved: - [ ] stray",
    ]


def test_tasks_md_is_written_after_the_files_that_take_its_text(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, TASKS)
    written = []
    real = Path.write_bytes
    monkeypatch.setattr(
        Path, "write_bytes", lambda p, data: written.append(p.name) or real(p, data)
    )
    split_tasks.main([str(repo), "--write"])
    assert written == ["tasks-parked.md", "tasks-completed.md", "tasks.md"]


@pytest.mark.parametrize("name", ["tasks.md", "tasks-completed.md"])
def test_a_file_that_is_not_utf8_is_a_refusal(tmp_path, capsys, name):
    repo = make_repo(tmp_path, TASKS)
    (repo / "docs" / name).write_bytes(b"\xff\n")
    before = snapshot(repo)
    assert split_tasks.main([str(repo), "--write"]) == 2
    assert snapshot(repo) == before
    assert "utf-8" in capsys.readouterr().err
