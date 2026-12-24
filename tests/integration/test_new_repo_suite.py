"""The repo that scripts/new_repo.py writes, running its own suite on this environment."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_the_seeded_suite_passes(tmp_path):
    where = tmp_path / "seeded_tool"
    command = [sys.executable, str(ROOT / "scripts" / "new_repo.py"), str(where)]
    subprocess.run(command, check=True, capture_output=True)
    env = os.environ | {"PYTHONPATH": str(where / "src")}
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    result = subprocess.run(command, cwd=where, env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout[-2000:]
