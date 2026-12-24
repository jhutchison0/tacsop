"""Characterization tests for .claude/hooks/post-tool-shift-left-audit.sh.

The hook is bash, so these tests drive it the way the harness does: a JSON
payload on stdin, then read the audit log it appends to. Each test builds a
throwaway git repo because the hook resolves the project root with
`git rev-parse`.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "post-tool-shift-left-audit.sh"

pytestmark = pytest.mark.skipif(
    shutil.which("jq") is None or shutil.which("git") is None,
    reason="the hook needs jq and git on PATH",
)


def _own_git_env() -> dict[str, str]:
    """The environment without the variables that point git at another repository.

    Git exports GIT_DIR to a hook that runs in a linked worktree. A suite run from
    such a hook must still build its throwaway repos where it says it does.
    """
    locators = subprocess.run(
        ["git", "rev-parse", "--local-env-vars"], capture_output=True, text=True
    ).stdout.split()
    return {k: v for k, v in os.environ.items() if k not in locators}


def _repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, env=_own_git_env())
    (tmp_path / "src" / "myproject").mkdir(parents=True)
    (tmp_path / "src" / "myproject" / "widgets.py").write_text("def thing():\n    return 1\n")
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    (tmp_path / ".claude").mkdir()
    return tmp_path


def _run_hook_result(edited: Path) -> subprocess.CompletedProcess:
    payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(edited)}})
    return subprocess.run(["bash", str(HOOK)], input=payload, text=True, capture_output=True)


def _run_hook(repo: Path, edited: Path) -> str:
    result = _run_hook_result(edited)
    assert result.returncode == 0, "the hook must exit 0 on every path"
    log = repo / ".claude" / "audits" / "shift-left-violations.log"
    return log.read_text() if log.exists() else ""


# The warning's channel. Claude never sees stderr from a hook that exits 0, and a
# PostToolUse hook cannot undo a write, so the warning travels as one JSON object
# on stdout: `hookSpecificOutput.additionalContext` for the agent, `systemMessage`
# for the user (hooks reference, "Exit code 0" and "PostToolUse decision control",
# read 2026-10-22). Until then the hook wrote to stderr, which reached nobody.


def test_missing_partner_sends_the_warning_as_additional_context(tmp_path):
    repo = _repo(tmp_path)
    result = _run_hook_result(repo / "src" / "myproject" / "widgets.py")
    assert result.returncode == 0
    out = json.loads(result.stdout)  # one JSON object and nothing else on stdout
    specific = out["hookSpecificOutput"]
    assert specific["hookEventName"] == "PostToolUse"
    assert "No test partner" in specific["additionalContext"]
    assert "tests/**/test_widgets.py" in specific["additionalContext"]


def test_missing_partner_tells_the_user_too(tmp_path):
    repo = _repo(tmp_path)
    result = _run_hook_result(repo / "src" / "myproject" / "widgets.py")
    out = json.loads(result.stdout)
    assert "widgets.py" in out["systemMessage"]


def test_missing_partner_writes_nothing_to_stderr(tmp_path):
    repo = _repo(tmp_path)
    result = _run_hook_result(repo / "src" / "myproject" / "widgets.py")
    assert result.stderr == ""


def test_found_partner_prints_nothing(tmp_path):
    repo = _repo(tmp_path)
    (repo / "tests" / "unit" / "test_widgets.py").write_text("import pytest\n")
    result = _run_hook_result(repo / "src" / "myproject" / "widgets.py")
    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


def test_feature_named_partner_prints_nothing(tmp_path):
    repo = _repo(tmp_path)
    (repo / "tests" / "unit" / "test_feature.py").write_text("from src.myproject.widgets import thing\n")
    result = _run_hook_result(repo / "src" / "myproject" / "widgets.py")
    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


def test_hostile_path_characters_keep_the_object_parseable(tmp_path):
    repo = _repo(tmp_path)
    # A backslash is not in the name: the hook normalizes Windows separators by
    # turning every backslash into a slash, so a Linux path that carries one is
    # silently out of scope (known limit, gate review 2026-10-22, S1).
    odd = repo / "src" / "myproject" / 'q"uote\nline'
    odd.mkdir()
    (odd / "thing.py").write_text("x = 1\n")
    result = _run_hook_result(odd / "thing.py")
    assert result.returncode == 0
    out = json.loads(result.stdout)
    assert str(odd / "thing.py") in out["hookSpecificOutput"]["additionalContext"]


def test_without_jq_the_hook_is_silent(tmp_path):
    repo = _repo(tmp_path)
    payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(repo / "src" / "myproject" / "widgets.py")}})
    empty_path = tmp_path / "no-tools"
    empty_path.mkdir()
    result = subprocess.run(
        [shutil.which("bash"), str(HOOK)],
        input=payload, text=True, capture_output=True, env={"PATH": str(empty_path)},
    )
    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


@pytest.mark.parametrize(
    "line",
    [
        "from myproject.widgets import thing\n",
        "import myproject.widgets\n",
        "from myproject import widgets\n",
        "from myproject import thing, widgets\n",
        # Tests in a repo laid out like the template before 2026-12-22 import with the src. prefix
        # (agent-eval, 2026-10-06: 53 such imports, 0 bare, so the fallback never fired).
        "from src.myproject.widgets import thing\n",
        "import src.myproject.widgets\n",
        "from src.myproject import widgets\n",
    ],
)
def test_feature_named_test_that_imports_the_module_counts_as_partner(tmp_path, line):
    repo = _repo(tmp_path)
    (repo / "tests" / "unit" / "test_feature.py").write_text(line)
    log = _run_hook(repo, repo / "src" / "myproject" / "widgets.py")
    assert "OK_TEST_EXISTS" in log
    assert "test_feature.py" in log
    assert "MISSING_TEST" not in log


@pytest.mark.parametrize(
    "line",
    [
        "from myproject.other import thing\n",
        "from myproject import widgetsx\n",
        "import myproject.widgets_extra\n",
        "import myprojectXwidgets\n",
    ],
)
def test_module_nobody_imports_still_logs_missing(tmp_path, line):
    repo = _repo(tmp_path)
    (repo / "tests" / "unit" / "test_feature.py").write_text(line)
    log = _run_hook(repo, repo / "src" / "myproject" / "widgets.py")
    assert "MISSING_TEST" in log
    assert "OK_TEST_EXISTS" not in log


def test_name_matched_partner_still_wins(tmp_path):
    repo = _repo(tmp_path)
    (repo / "tests" / "unit" / "test_widgets.py").write_text("import pytest\n")
    log = _run_hook(repo, repo / "src" / "myproject" / "widgets.py")
    assert "OK_TEST_EXISTS" in log
    assert "test_widgets.py" in log


def test_an_inherited_git_dir_does_not_move_the_audit_log(tmp_path, monkeypatch):
    # Found 2026-11-15: with GIT_DIR and GIT_WORK_TREE inherited, `git rev-parse
    # --show-toplevel` named the other repository and the hook wrote its log there.
    other = tmp_path / "other"
    other.mkdir()
    subprocess.run(["git", "init", "-q", str(other)], check=True, env=_own_git_env())
    (tmp_path / "mine").mkdir()
    repo = _repo(tmp_path / "mine")
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    log = _run_hook(repo, repo / "src" / "myproject" / "widgets.py")
    assert "MISSING_TEST" in log
    assert not (other / ".claude").exists()


# The hook names no package. A repo cloned from the template renames its package on
# day one, and a glob that still says `myproject` audits nothing and says nothing.


def test_a_renamed_package_is_audited_without_editing_the_hook(tmp_path):
    repo = _repo(tmp_path)
    (repo / "src" / "myproject").rename(repo / "src" / "renamed")
    log = _run_hook(repo, repo / "src" / "renamed" / "widgets.py")
    assert "MISSING_TEST" in log


def test_a_file_directly_under_src_is_not_audited(tmp_path):
    repo = _repo(tmp_path)
    (repo / "src" / "setup_helper.py").write_text("x = 1\n")
    assert _run_hook(repo, repo / "src" / "setup_helper.py") == ""


def test_a_checkout_under_a_folder_named_src_is_not_a_source_tree(tmp_path):
    parent = tmp_path / "src"
    parent.mkdir()
    repo = _repo(parent)
    (repo / "scripts").mkdir()
    (repo / "scripts" / "deploy.py").write_text("x = 1\n")
    assert _run_hook(repo, repo / "scripts" / "deploy.py") == ""


def test_a_source_tree_below_the_repository_root_is_audited(tmp_path):
    repo = _repo(tmp_path)
    nested = repo / "backend" / "src" / "renamed"
    nested.mkdir(parents=True)
    (nested / "widgets.py").write_text("x = 1\n")
    assert "MISSING_TEST" in _run_hook(repo, nested / "widgets.py")


def test_a_checkout_reached_through_a_symlink_is_audited(tmp_path):
    (tmp_path / "real").mkdir()
    repo = _repo(tmp_path / "real")
    link = tmp_path / "link"
    try:
        link.symlink_to(repo, target_is_directory=True)
    except OSError:
        pytest.skip("this account may not create symlinks")
    assert "MISSING_TEST" in _run_hook(repo, link / "src" / "myproject" / "widgets.py")


def test_a_backslash_path_is_audited(tmp_path):
    # Windows sends file_path with backslashes; every later step has to read the normalized form.
    repo = _repo(tmp_path)
    edited = str(repo / "src" / "myproject" / "widgets.py").replace("/", "\\")
    assert "MISSING_TEST" in _run_hook(repo, edited)


def test_a_nested_tree_finds_its_feature_named_partner_under_a_folder_named_src(tmp_path):
    # The import scan names the module from the path inside the repository; cut at the
    # first `src/` of the full path instead, it looks for `repo.backend.src.app.x`.
    parent = tmp_path / "src"
    parent.mkdir()
    repo = _repo(parent / "repo")
    (repo / "backend" / "src" / "app").mkdir(parents=True)
    (repo / "backend" / "src" / "app" / "ledger.py").write_text("x = 1\n")
    (repo / "tests" / "unit" / "test_feature.py").write_text("from app.ledger import x\n")
    log = _run_hook(repo, repo / "backend" / "src" / "app" / "ledger.py")
    assert "OK_TEST_EXISTS" in log and "MISSING_TEST" not in log


def _silent(result):
    return (result.returncode, result.stdout, result.stderr) == (0, "", "")


@pytest.mark.parametrize("name", ["NOTES.md", "__init__.py", "conftest.py", "test_x.py", "x_test.py"])
def test_a_file_the_hook_skips_leaves_no_trace(tmp_path, name):
    repo = _repo(tmp_path)
    (repo / "src" / "myproject" / name).write_text("x = 1\n")
    assert _silent(_run_hook_result(repo / "src" / "myproject" / name))
    assert not (repo / ".claude" / "audits").exists()


def test_out_of_scope_in_a_checkout_under_src_leaves_no_trace(tmp_path):
    (tmp_path / "src").mkdir()
    repo = _repo(tmp_path / "src" / "repo")
    (repo / "scripts").mkdir()
    for edited in (repo / "scripts" / "deploy.py", repo / "src" / "solo.py"):
        edited.write_text("x = 1\n")
        assert _silent(_run_hook_result(edited))
    assert not (repo / ".claude" / "audits").exists()


def test_a_symlink_under_a_folder_named_src_is_not_a_source_tree(tmp_path):
    (tmp_path / "src").mkdir()
    repo = _repo(tmp_path / "real")
    (repo / "scripts").mkdir()
    (repo / "scripts" / "deploy.py").write_text("x = 1\n")
    try:
        (tmp_path / "src" / "link").symlink_to(repo, target_is_directory=True)
    except OSError:
        pytest.skip("this machine cannot create symlinks")
    assert _run_hook(repo, tmp_path / "src" / "link" / "scripts" / "deploy.py") == ""


def test_a_file_outside_any_repository_leaves_no_trace(tmp_path):
    edited = tmp_path / "src" / "app" / "x.py"
    edited.parent.mkdir(parents=True)
    edited.write_text("x = 1\n")
    assert _silent(_run_hook_result(edited))


def test_a_repository_without_claude_code_config_is_left_alone(tmp_path):
    repo = _repo(tmp_path)
    (repo / ".claude").rmdir()
    assert _silent(_run_hook_result(repo / "src" / "myproject" / "widgets.py"))
    assert not (repo / ".claude").exists()


def test_a_source_tree_inside_tests_is_a_fixture(tmp_path):
    repo = _repo(tmp_path)
    fixture = repo / "tests" / "fixtures" / "src" / "app" / "x.py"
    fixture.parent.mkdir(parents=True)
    fixture.write_text("x = 1\n")
    assert _run_hook(repo, fixture) == ""


# A repo whose source sits elsewhere names it in .claude/project/audit-paths, one
# pattern a line from the repository root. Five consumers keep code outside
# src/<package>/, and without this the shared hook went quiet in them.


def _file(repo: Path, name: str, text: str = "x = 1\n") -> Path:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def _audit_paths(repo: Path, text: str) -> None:
    _file(repo, ".claude/project/audit-paths", text)


@pytest.mark.parametrize("pattern,name", [
    ("scripts/*.py", "scripts/calibrate.py"),
    ("scripts/*.py", "scripts/calibration/calibrate_pan.py"),  # `*` crosses folders, as in the hook
    ("src/*.py", "src/feeds.py"),
    ("blender/scripts/*.py", "blender/scripts/render.py"),
])
def test_a_path_the_repo_names_is_audited(tmp_path, pattern, name):
    repo = _repo(tmp_path)
    edited = _file(repo, name)
    assert _run_hook(repo, edited) == ""
    _audit_paths(repo, f"# where our code is\n\ntools/*.py\n{pattern}\n")
    assert "MISSING_TEST" in _run_hook(repo, edited)


def test_an_import_inside_a_test_function_counts_as_partner(tmp_path):
    repo = _repo(tmp_path)
    _file(repo, "tests/unit/test_feature.py", "def test_it():\n    from myproject.widgets import thing\n    assert thing()\n")
    assert "OK_TEST_EXISTS" in _run_hook(repo, repo / "src" / "myproject" / "widgets.py")


def test_named_paths_add_to_the_package_and_open_nothing_else(tmp_path):
    repo = _repo(tmp_path)
    _audit_paths(repo, "scripts/*.py\r\n")  # a Windows checkout's line endings
    assert "MISSING_TEST" in _run_hook(repo, repo / "src" / "myproject" / "widgets.py")
    before = _run_hook(repo, _file(repo, "scripts/go.py"))
    assert before.count("MISSING_TEST") == 2
    for name in ("other/go.py", "x/scripts/go.py", "tests/scripts/helper.py"):
        assert _run_hook(repo, _file(repo, name)) == before


def test_a_pattern_is_matched_and_never_run(tmp_path):
    repo = _repo(tmp_path)
    _audit_paths(repo, f"$(touch {tmp_path}/ran)\n`touch {tmp_path}/ran`\nscripts/*.py")  # no last newline
    assert "MISSING_TEST" in _run_hook(repo, _file(repo, "scripts/go.py"))
    assert not (tmp_path / "ran").exists()


def test_the_partner_may_sit_in_the_nearest_tests_folder(tmp_path):
    repo = _repo(tmp_path)
    _audit_paths(repo, "game/*.py\n")
    edited = _file(repo, "game/maps/tiles.py")
    assert "MISSING_TEST" in _run_hook(repo, edited)
    _file(repo, "game/tests/test_tiles.py")
    assert "OK_TEST_EXISTS" in _run_hook(repo, edited).splitlines()[-1]
    assert _run_hook(repo, _file(repo, "game/tests/helpers.py")).count("\n") == 2  # a test folder is not source


@pytest.mark.parametrize("test_file,line", [
    ("tests/test_feature.py", "from scripts.go import run"),
    ("scripts/tests/test_feature.py", "from go import run"),
])
def test_a_feature_named_partner_is_found_outside_src(tmp_path, test_file, line):
    repo = _repo(tmp_path)
    _audit_paths(repo, "scripts/*.py\n")
    _file(repo, test_file, line + "\n")
    assert "OK_TEST_EXISTS" in _run_hook(repo, _file(repo, "scripts/go.py"))


def test_a_tests_folder_inside_a_package_is_still_source(tmp_path):
    repo = _repo(tmp_path)
    assert "MISSING_TEST" in _run_hook(repo, _file(repo, "src/myproject/tools/tests/run_trial.py"))
