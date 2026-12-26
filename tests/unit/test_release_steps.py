"""The release and undo commands in docs/propagation-protocol.md, run as written against a local hub.

Every machine follows `stable`, so a command here that fails, or moves the wrong commit, reaches all of them.
"""

import re
import shutil
import subprocess

import pytest

from tests.shipped import ROOT

BLOCKS = re.findall(r"```bash\n(.*?)```", (ROOT / "docs" / "propagation-protocol.md").read_text(encoding="utf-8"), re.S)
RELEASE = next(block for block in BLOCKS if "git tag" in block)
UNDO = next(block for block in BLOCKS if "--force-with-lease" in block)
SHELLS = [pytest.param(shell, marks=pytest.mark.skipif(shutil.which(shell) is None, reason=f"needs {shell}")) for shell in ("bash", "zsh")]


@pytest.fixture(params=SHELLS)
def hub(request, tmp_path, monkeypatch):
    """A clone with main at three commits and `stable` at the first; returns (run a script there, commit ids)."""
    for who in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{who}_NAME", "t")
        monkeypatch.setenv(f"GIT_{who}_EMAIL", "t@example.invalid")

    def run(script, where="work"):
        return subprocess.run([request.param, "-c", script], cwd=tmp_path / where, capture_output=True, text=True)

    made = run("""git init -q --bare hub.git && git init -q -b main work && cd work && git remote add origin ../hub.git
        for n in 1 2 3; do git commit -q --allow-empty -m $n; done
        git push -q origin main main~2:refs/heads/stable && git log --format=%H --reverse""", ".")
    assert made.returncode == 0, made.stderr
    return run, made.stdout.split()


def _stable(run) -> str:
    return run("git rev-parse stable", "hub.git").stdout.strip()


def _tags(run) -> list[str]:
    return run("git tag", "hub.git").stdout.split()


def test_a_release_moves_stable_to_the_named_commit_and_tags_it(hub):
    run, (_, second, third) = hub
    result = run(RELEASE.replace("<commit>", second))
    assert _stable(run) == second, result.stderr
    assert len(_tags(run)) == 1 and _tags(run)[0].startswith("release-")
    assert third[:7] in result.stdout  # the log shows what waits on main


def test_a_commit_that_is_not_on_main_is_not_released(hub):
    run, (first, *_) = hub
    stray = run("git switch -qc stray && git commit -q --allow-empty -m stray && git rev-parse HEAD").stdout.strip()
    run(RELEASE.replace("<commit>", stray))
    assert _stable(run) == first and _tags(run) == []


def test_the_undo_moves_stable_back_and_only_from_the_commit_named(hub):
    run, (first, second, third) = hub
    run(RELEASE.replace("<commit>", third))
    run(UNDO.replace("<bad commit>", second).replace("<good commit>", first))
    assert _stable(run) == third
    result = run(UNDO.replace("<bad commit>", third).replace("<good commit>", first))
    assert _stable(run) == first, result.stderr
