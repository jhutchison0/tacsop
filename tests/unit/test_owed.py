"""scripts/owed.sh prints what a repo on the plugin still owes by hand, and nothing when it owes nothing.

`/sop:session-start` runs it from the plugin's own folder. Each check looks at the
repo, so no list of what was delivered can go stale.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.shipped import ROOT, shipped_files, shipped_skills
from tests.unit.test_session_start_any_repo import _block

SCRIPT = ROOT / "scripts" / "owed.sh"

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")

CLEAN = {
    ".claude/settings.json": "{}\n",
    ".gitignore": ".claude/audits/\n.claude/agent-memory/\n.claude/settings.local.json\n",
    ".gitattributes": "* text=auto\n",
    "CLAUDE.md": "# Tool\n",
    "LANGUAGE.md": "# Words\n\n## Cruft Words (Banned)\n",
    "config/project.yaml": "project:\n  name: tool\n",
    "pyproject.toml": '[project]\nrequires-python = ">=3.11"\n[tool.pytest.ini_options]\naddopts = ["-p", "tests.isolation"]\n',
    "tests/test_a.py": "def test_a(): pass\n",
}

# check -> the files that make a repo owe it (None deletes one)
OWES = {
    "notice": {".claude/upstream-update.md": "## 2026-01-01: Old\n"},
    "copies": {".claude/commands/pcc.md": "copy\n"},
    "kernels": {"CLAUDE.md": "# Tool\n\n## Claim Style\n\n1. A rule.\n"},
    "settings": {".gitignore": ".claude/\n"},
    "marketplace": {".claude/settings.json": '{"extraKnownMarketplaces": {"tacsop": {"source": {"repo": "jhutchison0/tacsop"}}}}\n'},
    "ignore": {".gitignore": ".claude/audits/\n"},
    "gitattributes": {".gitattributes": None},
    "state": {"config/project.yaml": "state:\n  last_session: x\n"},
    "formats": {"docs/session-doc-format.md": "# Old\n"},
    "words": {"LANGUAGE.md": "# Words\n"},
    "python": {"pyproject.toml": CLEAN["pyproject.toml"].replace("3.11", "3.9")},
    "ci": {".github/workflows/ci.yml": "steps:\n  - uses: astral-sh/setup-uv@v6\n  - run: uv venv\n"},
    "isolation": {"pyproject.toml": '[project]\nrequires-python = ">=3.11"\n'},
    "notebook-leak": {"tests/unit/test_notebooks.py": "def test_tour(): pass\n"},
    "timezone": {"src/tool/clock.py": "from zoneinfo import ZoneInfo\nZ = ZoneInfo('UTC')\n"},
    "exponential": {"src/tool/value_functions.py": "def exponential(x, rate):\n    return x / rate\n"},
    "lake": {".claude/skills/lake-conventions/SKILL.md": "old copy\n"},
    "audit-paths": {".claude/project/audit-paths": "./tools/*.py\n"},
    "scientist": {".claude/agents/decision-scientist.md": "old copy\n"},
}


def _repo(where: Path, files: dict[str, str | None]) -> Path:
    where.mkdir(exist_ok=True)
    subprocess.run(["git", "init", "-q", str(where)], check=True)
    for name, text in files.items():
        if text is not None:
            (where / name).parent.mkdir(parents=True, exist_ok=True)
            (where / name).write_text(text)
    subprocess.run(["git", "-C", str(where), "add", "."], check=True)
    return where


def _owed(repo: Path) -> list[str]:
    result = subprocess.run(["bash", str(SCRIPT)], cwd=repo, capture_output=True, text=True)
    assert (result.returncode, result.stderr) == (0, "")
    lines = result.stdout.splitlines()
    assert all(re.match(r"OWED [a-z-]+: \S", line) for line in lines), lines
    return [line.split()[1].rstrip(":") for line in lines]


def test_a_repo_that_owes_nothing_hears_nothing(tmp_path):
    assert _owed(_repo(tmp_path / "r", CLEAN)) == []


@pytest.mark.parametrize("check", OWES)
def test_each_check_fires_on_its_own_fault_and_no_other(tmp_path, check):
    assert _owed(_repo(tmp_path / "r", CLEAN | OWES[check])) == [check]


def test_a_repo_may_decline_a_check(tmp_path):
    files = CLEAN | OWES["python"] | {".claude/project/declined": "# we ship to an old box\npython\n"}
    assert _owed(_repo(tmp_path / "r", files)) == []


def test_agent_memory_a_repo_tracks_on_purpose_is_not_owed(tmp_path):
    files = CLEAN | {".gitignore": ".claude/audits/\n.claude/settings.local.json\n", ".claude/agent-memory/a/MEMORY.md": "x\n"}
    assert _owed(_repo(tmp_path / "r", files)) == []


def test_it_reads_the_whole_repo_from_a_subfolder(tmp_path):
    repo = _repo(tmp_path / "r", CLEAN | OWES["copies"] | {"docs/a.md": "x\n"})
    assert _owed(repo / "docs") == ["copies"]


def test_outside_a_repo_it_says_nothing(tmp_path):
    assert _owed(tmp_path) == []


def test_a_name_git_would_quote_is_read(tmp_path):
    assert _owed(_repo(tmp_path / "r", CLEAN | {"src/tool/horló\u0301.py": OWES["timezone"]["src/tool/clock.py"]})) == ["timezone"]


def test_a_tracked_file_that_is_gone_prints_no_error(tmp_path):
    repo = _repo(tmp_path / "r", CLEAN | OWES["timezone"])
    (repo / "src/tool/clock.py").unlink()
    assert _owed(repo) == []


def test_declining_one_check_silences_no_other(tmp_path):
    files = CLEAN | OWES["notice"] | OWES["python"] | {".claude/project/declined": "not\nice\npython-3\n"}
    assert sorted(_owed(_repo(tmp_path / "r", files))) == ["notice", "python"]


@pytest.mark.parametrize("pattern", ["/scripts/*.py", "*/scripts/*.py", "./scripts/*.py", "scripts/*.py ", "scripts/*.py"])
def test_an_audit_path_that_can_never_match_is_owed(tmp_path, pattern):
    files = CLEAN | {".claude/project/audit-paths": f"# note\n{pattern}\n", "scripts/a.py": "x = 1\n"}
    assert _owed(_repo(tmp_path / "r", files)) == ([] if pattern == "scripts/*.py" else ["audit-paths"])


@pytest.mark.parametrize("settings,owed", [
    ('{"permissions": {"additionalDirectories": ["../github/tacsop"]}}', []),
    ('{"extraKnownMarketplaces": {"other": {"source": {"repo": "someone/tacsop"}}}}', []),
    ('{"extraKnownMarketplaces": {"tacsop": {"source": {"url": "https://example.invalid/tacsop.git"}}}}', ["marketplace"]),
    ('{"extraKnownMarketplaces": {"tacsop": {"source": {"repo": "x/tacsop", "ref": "stable"}}}}', ["marketplace"]),
])
def test_only_the_marketplace_entry_itself_is_owed(tmp_path, settings, owed):
    assert _owed(_repo(tmp_path / "r", CLEAN | {".claude/settings.json": settings})) == owed


def test_an_install_made_in_this_repo_alone_is_owed_and_the_machines_is_not(tmp_path, monkeypatch):
    # It wins over the machine's one and stays at its old commit.
    repo, other = _repo(tmp_path / "r", CLEAN), tmp_path / "other"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))
    record = tmp_path / "config" / "plugins" / "installed_plugins.json"
    record.parent.mkdir(parents=True)
    machine, elsewhere = {"scope": "user"}, {"scope": "project", "projectPath": str(other)}
    record.write_text(json.dumps({"plugins": {"sop@tacsop": [machine, elsewhere]}}))
    assert _owed(repo) == []
    for scope in ("project", "local"):
        record.write_text(json.dumps({"plugins": {"sop@tacsop": [machine, {"scope": scope, "projectPath": str(repo)}]}}))
        assert _owed(repo) == ["install"]
    # The setup script puts the repo's settings back; a git restore here would drop unsaved ones.
    line = subprocess.run(["bash", str(SCRIPT)], cwd=repo, capture_output=True, text=True).stdout
    assert "scripts/setup_machine.sh" in line and "git restore" not in line


def test_every_check_in_the_script_is_tested():
    assert set(re.findall(r"(?m)^owe ([a-z-]+) ", SCRIPT.read_text(encoding="utf-8"))) == {*OWES, "install"}


@pytest.mark.parametrize("path", [p.relative_to(ROOT).as_posix() for p in shipped_files()])
def test_a_copy_of_any_shipped_file_is_seen(tmp_path, path):
    if path.endswith("session-start-kernels.sh"):
        pytest.skip("no repo ever held a copy of the plugin's own hook")
    assert "copies" in _owed(_repo(tmp_path / "r", CLEAN | {path: "copy\n"}))


def test_the_plugins_lake_copy_is_not_owed(tmp_path):
    repo = _repo(tmp_path / "r", CLEAN)
    shutil.copytree(ROOT / ".claude/skills/lake-conventions", repo / ".claude/skills/lake-conventions")
    assert "lake-conventions" not in shipped_skills()
    assert _owed(repo) == []


@pytest.mark.parametrize("root,said", [(str(ROOT), "OWED notice"), ("", "")])
def test_session_start_runs_it_from_the_plugin_and_not_in_the_hub(tmp_path, root, said):
    repo = _repo(tmp_path / "r", CLEAN | OWES["notice"])
    block = _block("3.6").replace("${CLAUDE_PLUGIN_ROOT}", root)
    result = subprocess.run(["bash", "-c", block], cwd=repo, capture_output=True, text=True)
    assert (result.returncode, result.stderr) == (0, "")
    assert said in result.stdout and bool(result.stdout) == bool(said)


def test_session_start_names_the_release_it_runs(tmp_path):
    # The plugin's folder is named for its commit; without this no session says which one it has.
    cache = tmp_path / "sop" / "0123456789ab"
    (cache / "scripts").mkdir(parents=True)
    (cache / "scripts" / "owed.sh").write_text("echo 'OWED x: y (z)'\n")
    result = subprocess.run(["bash", "-c", _block("3.6").replace("${CLAUDE_PLUGIN_ROOT}", str(cache))], capture_output=True, text=True)
    assert result.stdout.splitlines() == ["sop plugin: 0123456789ab", "OWED x: y (z)"]
