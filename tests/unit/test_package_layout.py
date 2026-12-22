"""The package imports by its own name once installed, never through `src`."""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES_SRC_ON_PURPOSE = {"test_package_layout.py", "test_shift_left_hook.py"}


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

    assert Path(myproject.__file__).is_relative_to(ROOT)


def test_pytest_puts_src_on_the_path(pytestconfig):
    assert ROOT / "src" in pytestconfig.getini("pythonpath")


def test_nothing_imports_through_src():
    # pytest has the repo root on its path, where `src` still resolves: the suite passes and a script fails.
    old_form = re.compile(r"\b(?:from|import) src(?:\.| import\b)|[\"']src\.\w+\.")
    files = [p for top in ("src", "tests", "scripts", "notebooks") for p in (ROOT / top).rglob("*") if p.suffix in {".py", ".ipynb"}]
    assert [p.name for p in files if p.name not in NAMES_SRC_ON_PURPOSE and old_form.search(p.read_text(encoding="utf-8"))] == []


def test_src_holds_no_init():
    assert not (ROOT / "src" / "__init__.py").exists()
