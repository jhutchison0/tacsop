"""/session-start runs in a repo the hub did not seed.

The plugin sends one session-start to every repo. Many have no machine module, or
keep it somewhere else, and some have no venv. Each test runs the command's own
bash block, as a session does, in a throwaway repo.
"""

import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest

COMMAND = Path(__file__).resolve().parents[2] / ".claude" / "commands" / "session-start.md"

pytestmark = pytest.mark.skipif(
    shutil.which("bash") is None or shutil.which("git") is None, reason="the blocks need bash and git on PATH"
)


def _step(number: str) -> str:
    found = re.search(rf"^## Step {re.escape(number)}:.*?(?=^## )", COMMAND.read_text(encoding="utf-8"), re.S | re.M)
    assert found, f"no Step {number}"
    return found.group(0)


def _block(number: str) -> str:
    (block,) = re.findall(r"^```bash\n(.*?)^```$", _step(number), re.S | re.M)
    return block


@pytest.fixture
def repo(tmp_path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    python = tmp_path / ".venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
    python.chmod(0o755)
    return tmp_path


def _track(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    subprocess.run(["git", "-C", str(repo), "add", name], check=True)


def _run(block: str, repo: Path) -> str:
    result = subprocess.run(["bash", "-c", block], cwd=repo, capture_output=True, text=True)
    assert (result.returncode, result.stderr) == (0, "")
    return result.stdout.strip()


@pytest.mark.parametrize("home", ["src/tool/utils", "src/tool", "src", "src/ops"])
def test_the_machine_module_is_found_wherever_it_lives(repo, home):
    _track(repo, f"{home}/machine.py", "import socket\nsocket.gethostname()\nprint('box (workstation)')\n")
    assert _run(_block("1.5"), repo) == "box (workstation)"


def test_a_module_that_only_ends_in_machine_is_not_it(repo):
    _track(repo, "src/tool/state_machine.py", "print('wrong')\n")
    assert _run(_block("1.5"), repo) == f"{socket.gethostname()} (no machine module under src/)"


def test_a_machine_module_of_another_kind_is_not_run(repo):
    _track(repo, "src/tool/machine.py", "print('a lathe')\n")
    assert _run(_block("1.5"), repo) == f"{socket.gethostname()} (no machine module under src/)"


def test_a_repo_with_no_venv_says_so(repo):
    _track(repo, "src/tool/utils/machine.py", "import socket\nprint(socket.gethostname())\n")
    shutil.rmtree(repo / ".venv")
    assert _run(_block("1.5"), repo) == f"{socket.gethostname()} (no venv here, so src/tool/utils/machine.py did not run)"


@pytest.mark.parametrize("number,file", [("1", "config/project.yaml"), ("3.5", "docs/tasks.md"), ("3.7", "docs/gaps.md")])
def test_a_missing_file_is_reported_and_not_an_error(number, file):
    step = _step(number)
    assert file in step
    assert "Where the repo has none, say so in one line and go on" in step


def test_the_sync_step_passes_over_a_repo_with_no_upstream(repo):
    health = re.findall(r"^```bash\n(.*?)^```$", _step("4"), re.S | re.M)[0]
    sync = "\n".join(line for line in health.splitlines() if "@{u}" in line)
    assert _run(sync, repo) == "no upstream: nothing to sync"
