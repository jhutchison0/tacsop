"""The README's new-repo block, run as a reader would paste it.

Everything before the environment steps runs against a local clone, so the test needs
no network. The clone holds the last commit, not the working tree. The full block,
with its install and suite, is run by hand before a release.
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
    section = (ROOT / "README.md").read_text(encoding="utf-8").split("## Line of Effort 1", 1)[1]
    block = re.search(r"^```bash\n(.*?)^```$", section, re.S | re.M).group(1)
    return block.split("uv venv", 1)[0].replace("https://github.com/jhutchison0/tacsop", str(ROOT))


@pytest.fixture(scope="module")
def new_repo(tmp_path_factory) -> Path:
    where = tmp_path_factory.mktemp("bootstrap")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {f"GIT_{who}_{what}": "t@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}
    result = subprocess.run(["bash", "-euo", "pipefail", "-c", _files_part()], cwd=where, env=env, capture_output=True, text=True)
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


def test_the_living_docs_name_no_missing_file(new_repo):
    result = subprocess.run(["bash", "-c", _file_pass()], cwd=new_repo, capture_output=True, text=True)
    assert result.stdout == ""


def test_the_first_commit_holds_everything(new_repo):
    status = subprocess.run(["git", "status", "--porcelain"], cwd=new_repo, capture_output=True, text=True)
    assert (status.returncode, status.stdout) == (0, "")
