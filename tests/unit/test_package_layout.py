"""The package imports by its own name once installed, never through `src`."""

import subprocess
import sys
from pathlib import Path


def _import(name: str, cwd) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", f"import {name}"], cwd=cwd, capture_output=True, text=True)


def test_the_package_imports_by_its_own_name(tmp_path):
    result = _import("myproject", tmp_path)
    assert result.returncode == 0, result.stderr


def test_src_is_not_a_package(tmp_path):
    assert _import("src.myproject", tmp_path).returncode != 0


def test_the_suite_tests_the_checkout_it_runs_in():
    # A worktree that shares the main checkout's .venv would otherwise import the main checkout's code.
    import myproject

    assert Path(myproject.__file__).is_relative_to(Path(__file__).resolve().parents[2])
