"""The README's new-repo block, run as a reader would paste it.

Everything before the environment steps runs against a local clone, so the test needs
no network; the new repo's suite then runs on this environment. The clone holds the last
commit, not the working tree, so commit an edit to the block's files before you run this.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from tests.unit.test_pcc_reference_integrity import _file_pass

ROOT = Path(__file__).resolve().parents[2]
HOOK = Path(".claude/hooks/post-tool-shift-left-audit.sh")
NAME = "my_new_project"


def _files_part() -> str:
    section = (ROOT / "README.md").read_text(encoding="utf-8").partition("## Line of Effort 1")[2]
    if not section or subprocess.run(["git", "-C", str(ROOT), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode:
        pytest.skip("this checkout has no new-repo block, or no commit to clone")
    block = re.search(r"^```bash\n(.*?)^```$", section, re.S | re.M).group(1)
    # The block ends in a group; the cut drops its closing parenthesis, so put it back.
    return (block.split("uv venv", 1)[0] + ")\n").replace("https://github.com/jhutchison0/tacsop", str(ROOT))


@pytest.fixture(scope="module")
def new_repo(tmp_path_factory) -> Path:
    where = tmp_path_factory.mktemp("bootstrap")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "commit.gpgsign", "GIT_CONFIG_VALUE_0": "false"}
    env |= {f"GIT_{who}_{what}": "t@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}
    result = subprocess.run(["bash", "-c", _files_part()], cwd=where, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return where / NAME


def test_no_file_keeps_the_template_name(new_repo):
    found = subprocess.run(["grep", "-rIl", "--exclude-dir=.git", "myproject", "."], cwd=new_repo, capture_output=True, text=True)
    assert found.stdout == ""


def test_the_package_imports_by_its_new_name(new_repo, tmp_path):
    env = os.environ | {"PYTHONPATH": str(new_repo / "src")}
    code = f"import {NAME}.utils.machine as m; print(m.__file__)"
    result = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert result.stdout.startswith(str(new_repo)), result.stderr


def test_the_audit_hook_travels_unedited(new_repo):
    assert (new_repo / HOOK).read_bytes() == (ROOT / HOOK).read_bytes()
    assert os.access(new_repo / HOOK, os.X_OK)


def test_no_hub_record_travels(new_repo):
    kept = sorted(p.name for d in ("sessions", "reviews", "plans") for p in (new_repo / "docs" / d).glob("*.md"))
    assert kept == ["CONOP-FORMAT.md", "OPORD-FORMAT.md"]
    assert "- [ ]" not in (new_repo / "docs" / "tasks.md").read_text(encoding="utf-8")
    assert not list((new_repo / "docs").glob("tasks-*.md"))


def test_the_plugin_channel_stays_in_the_hub(new_repo):
    # A copy that kept the marketplace file would offer a second marketplace of the same name.
    assert not (new_repo / ".claude-plugin").exists()
    assert not (new_repo / "scripts" / "new_repo.py").exists()
    assert not (new_repo / "scripts" / "seed").exists()


def test_the_living_docs_name_no_missing_file(new_repo):
    result = subprocess.run(["bash", "-c", _file_pass()], cwd=new_repo, capture_output=True, text=True)
    assert result.stdout == ""


def test_the_first_commit_holds_everything(new_repo):
    status = subprocess.run(["git", "status", "--porcelain"], cwd=new_repo, capture_output=True, text=True)
    assert (status.returncode, status.stdout) == (0, "")


def test_the_new_history_is_its_own(new_repo):
    def git(*arguments):
        return subprocess.run(["git", *arguments], cwd=new_repo, capture_output=True, text=True).stdout.strip()

    assert (git("rev-list", "--count", "HEAD"), git("remote")) == ("1", "")
    assert not (new_repo / "notebooks").exists()
    assert (new_repo / "docs" / "gaps.md").read_text(encoding="utf-8").count("\n| G") == 1
    assert (new_repo / "CHANGELOG.md").read_text(encoding="utf-8") == "# Changelog\n"


def test_the_new_suite_passes(new_repo):
    env = os.environ | {"PYTHONPATH": str(new_repo / "src")}
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    result = subprocess.run(command, cwd=new_repo, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout[-2000:]


@pytest.mark.parametrize("name", [NAME, "", "my-new-project", "_lead"])
def test_a_block_that_cannot_start_leaves_the_parent_folder_alone(tmp_path, name):
    # The block deletes .git and rewrites files. Run in the reader's own folder, it destroys their work.
    (tmp_path / NAME).mkdir()
    (tmp_path / NAME / "x").write_text("x")
    (tmp_path / "sibling.py").write_text("import myproject\n")
    (tmp_path / "README.md").write_text("mine\n")
    subprocess.run(["git", "init", "-q", "."], cwd=tmp_path, check=True)
    before = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    result = subprocess.run(["bash", "-c", _files_part().replace(NAME, name, 1)], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode != 0
    assert sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*")) == before
    assert (tmp_path / "README.md").read_text() == "mine\n"
    assert (tmp_path / "sibling.py").read_text() == "import myproject\n"
