"""/pcc check 6, run as shipped: a change to what judges the work lands alone."""

import re
import subprocess
from pathlib import Path

import pytest

PCC = Path(__file__).resolve().parents[2] / ".claude" / "commands" / "pcc.md"


def _staged(repo: Path, *names: str) -> str:
    block = re.search(r"^### 6\..*?^```bash\n(.*?)^```$", PCC.read_text(encoding="utf-8"), re.S | re.M).group(1)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    for name in names:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("x\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    return subprocess.run(["bash", "-c", block], cwd=repo, capture_output=True, text=True).stdout


GATES = [".claude/settings.json", ".claude/hooks/a.sh", ".claude/commands/pcc.md",
         ".claude/project/pcc.md", ".claude/project/pci.md", ".claude/project/audit-paths"]


@pytest.mark.parametrize("gate", GATES)
def test_a_gate_staged_with_work_is_flagged(tmp_path, gate):
    assert gate in _staged(tmp_path, gate, "src/tool/a.py")


def test_gates_alone_and_work_alone_pass(tmp_path):
    assert _staged(tmp_path / "gates", *GATES) == ""
    assert _staged(tmp_path / "work", "src/tool/a.py", ".claude/project/sitrep.md") == ""
