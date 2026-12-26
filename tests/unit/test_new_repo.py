"""scripts/new_repo.py writes a repo that takes its workflow from the `sop` plugin."""

import json
import re
import shutil
import socket
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path

import pytest
import yaml

from scripts import new_repo as script
from scripts.new_repo import COPIED, SEEDED
from tests.shipped import shipped_files
from tests.unit.test_pcc_reference_integrity import _file_pass
from tests.unit.test_session_start_any_repo import _block

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "new_repo.py"


def _run(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *arguments], capture_output=True, text=True)


def _files(repo: Path) -> dict[str, Path]:
    return {p.relative_to(repo).as_posix(): p for p in sorted(repo.rglob("*")) if p.is_file()}


@pytest.fixture(scope="module")
def new_repo(tmp_path_factory) -> Path:
    where = tmp_path_factory.mktemp("seed") / "my-new-tool"
    result = _run(str(where))
    assert result.returncode == 0, result.stderr
    return where


def test_the_package_takes_the_folder_name(new_repo):
    for name in ("__init__.py", "utils/__init__.py", "utils/logger.py", "utils/machine.py", "utils/gaps.py"):
        assert (new_repo / "src" / "my_new_tool" / name).is_file()
    assert "from my_new_tool.utils import machine" in (new_repo / "tests" / "unit" / "test_machine.py").read_text()


def test_no_file_keeps_the_template_name(new_repo):
    assert [name for name, path in _files(new_repo).items() if "myproject" in name or b"myproject" in path.read_bytes()] == []


@pytest.mark.parametrize("state", ["a file inside", "a file in its place"])
def test_an_occupied_destination_is_refused_untouched(tmp_path, state):
    where = tmp_path / "taken"
    if state == "a file inside":
        where.mkdir()
        (where / "keep.txt").write_text("mine")
    else:
        where.write_text("mine")
    before = sorted(tmp_path.rglob("*"))
    result = _run(str(where))
    assert result.returncode != 0
    assert "Traceback" not in result.stderr and "taken" in result.stderr
    assert sorted(tmp_path.rglob("*")) == before


def test_a_repo_inside_the_hub_is_refused():
    result = _run(str(ROOT / "my-tool"))
    assert result.returncode != 0 and "Traceback" not in result.stderr
    assert not (ROOT / "my-tool").exists()


def test_a_write_that_fails_part_way_names_what_it_left(tmp_path, monkeypatch):
    real, calls = Path.write_bytes, []

    def full_disk(self, data):
        calls.append(self)
        if len(calls) > 3:
            raise OSError("No space left on device")
        return real(self, data)

    monkeypatch.setattr(Path, "write_bytes", full_disk)
    monkeypatch.setattr(sys, "argv", ["new_repo.py", str(tmp_path / "tool")])
    with pytest.raises(SystemExit) as stopped:
        script.main()
    assert "No space left" in str(stopped.value) and f"delete {tmp_path / 'tool'}" in str(stopped.value)


def test_the_seed_folder_holds_only_the_listed_files():
    # Whatever sits there would travel: a stray .env is ignored by git, so nothing else would show it.
    seed = ROOT / "scripts" / "seed"
    assert sorted(SEEDED) == sorted(p.relative_to(seed).as_posix() for p in seed.rglob("*") if p.is_file())


def test_an_empty_folder_is_filled(tmp_path):
    where = tmp_path / "empty"
    where.mkdir()
    assert _run(str(where)).returncode == 0
    assert (where / "src" / "empty").is_dir()


@pytest.mark.parametrize("name", ["9lives", "has space", "dot.name", "_lead", "trail_", "café", "class", "logging", "json", "tests", "src",
                                  "yaml", "dotenv", "pytest", "hypothesis", "setuptools"])
def test_a_folder_name_that_cannot_be_a_package_is_refused(tmp_path, name):
    result = _run(str(tmp_path / name))
    assert result.returncode != 0
    assert "Traceback" not in result.stderr
    assert list(tmp_path.iterdir()) == []


def test_no_workflow_copy_and_no_hub_record_travels(new_repo):
    names = _files(new_repo)
    assert [n for n in names if n.startswith(".claude/")] == [".claude/settings.json"]
    assert [n for n in names if n.startswith(".claude-plugin/")] == []
    records = [n for n in names if n.startswith(("docs/sessions/", "docs/reviews/", "docs/plans/"))]
    assert records == ["docs/reviews/.gitkeep", "docs/sessions/.gitkeep"]
    assert not {".git", ".venv"} & {p.name for p in new_repo.iterdir()}
    for name in ("LICENSE", ".gitignore", ".gitattributes"):
        assert names[name].read_bytes() == (ROOT / name).read_bytes()


def test_the_settings_take_the_plugin_its_cache_read_and_the_hub_ask_rules(new_repo):
    hub = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    plugin = f"{catalog['plugins'][0]['name']}@{catalog['name']}"
    assert json.loads((new_repo / ".claude" / "settings.json").read_text(encoding="utf-8")) == {
        # No marketplace entry: a repo's own one outranks the machine's and stops its automatic update.
        "enabledPlugins": {plugin: True},
        "permissions": {
            "allow": [f"Read(~/.claude/plugins/cache/{catalog['name']}/{catalog['plugins'][0]['name']}/**)"],
            "ask": hub["permissions"].get("ask", []),
        },
    }


def test_the_ask_rules_are_read_from_the_hub_when_the_script_runs(tmp_path):
    hub = tmp_path / "hub"
    shutil.copytree(ROOT / "scripts" / "seed", hub / "scripts" / "seed")
    for name in (*COPIED, "LANGUAGE.md", "scripts/new_repo.py"):
        (hub / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, hub / name)
    (hub / ".claude").mkdir()
    rules = ["Bash(git clean*)", "Bash(mc rm*)"]
    (hub / ".claude" / "settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash"], "ask": rules}}))
    command = [sys.executable, str(hub / "scripts" / "new_repo.py"), str(tmp_path / "made")]
    subprocess.run(command, check=True, capture_output=True)
    written = json.loads((tmp_path / "made" / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert written["permissions"] == {"allow": ["Read(~/.claude/plugins/cache/tacsop/sop/**)"], "ask": rules}


def _text(repo: Path, name: str) -> str:
    return (repo / name).read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    return text.partition(f"## {heading}\n")[2].split("\n## ")[0].split("\n---")[0].strip()


def test_the_new_claude_md_leaves_house_style_to_the_plugin(new_repo):
    text = _text(new_repo, "CLAUDE.md")
    assert [kernel for kernel in ("Prose", "Figure", "Claim", "Picture") if f"{kernel} Style" in text] == []
    for needed in ("uv venv", "uv pip install --python .venv", "pytest", "config/project.yaml", "`sop` plugin"):
        assert needed in text


SETUP = "https://github.com/jhutchison0/tacsop#set-up-a-machine"


@pytest.mark.parametrize("place", ["printed steps", "CLAUDE.md", "README.md"])
def test_the_setup_points_at_the_one_place_that_says_how_and_names_no_command(new_repo, tmp_path, place):
    # One install per machine. A command copied into each repo goes stale there.
    text = _run(str(tmp_path / "tool")).stdout if place == "printed steps" else _text(new_repo, place)
    assert SETUP in text and "claude plugin" not in text


def test_the_hub_has_the_section_the_setup_points_at():
    section = _section(_text(ROOT, "README.md"), "Set Up a Machine")
    assert "scripts/setup_machine.sh" in section and "`jq`" in section


def test_the_new_claude_md_has_a_session_say_when_the_plugin_is_missing(new_repo):
    # A plugin that is not installed cannot say so, and an interactive session prints nothing.
    assert "If this session lists no `sop:` commands or skills, this machine is not set up: say so in your first reply" in " ".join(
        _text(new_repo, "CLAUDE.md").split())


TRUST = ('Then run `claude` here once and choose "Yes, I trust this folder". Until you do, Claude ignores this '
         "repo's read permission, and a `claude -p` run in its default mode cannot open a skill's extra files.")


@pytest.mark.parametrize("place", ["printed steps", "CLAUDE.md", "README.md"])
def test_the_setup_names_the_trust_step_after_the_install(new_repo, tmp_path, place):
    # Claude Code ignores a project's allow rule in an untrusted folder.
    text = _run(str(tmp_path / "tool")).stdout if place == "printed steps" else _text(new_repo, place)
    assert TRUST in " ".join(text.partition(SETUP)[2].split())


def test_the_new_claude_md_names_its_own_documents_and_the_prefixed_commands(new_repo):
    text = _text(new_repo, "CLAUDE.md")
    for name in ("docs/design/pillars.md", "docs/tasks.md", "docs/gaps.md"):
        assert name in text
    assert re.findall(r"`/(?!sop:)[a-z-]+`", text) == []


def test_session_start_runs_the_machine_module_of_a_seeded_repo(new_repo, tmp_path):
    repo = shutil.copytree(new_repo, tmp_path / "repo")
    python = repo / ".venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
    python.chmod(0o755)
    subprocess.run("git init -q . && git add src", shell=True, cwd=repo, check=True)
    result = subprocess.run(["bash", "-c", _block("1.5")], cwd=repo, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith(socket.gethostname()) and "no machine module" not in result.stdout


def test_the_glossary_carries_the_hub_banned_words(new_repo):
    hub = _section(_text(ROOT, "LANGUAGE.md"), "Cruft Words (Banned in Prose Artifacts)")
    assert hub and _section(_text(new_repo, "LANGUAGE.md"), "Cruft Words (Banned in Prose Artifacts)") == hub


def test_the_config_names_one_unknown_machine(new_repo):
    text = _text(new_repo, "config/project.yaml")
    config = yaml.safe_load(text)
    assert list(config["machines"]) == ["unknown"]
    assert "propagation" not in text
    assert config["paths"]["source"] == "src/my_new_tool"
    assert config["project"]["name"] == "my_new_tool"
    hosts = yaml.safe_load(_text(ROOT, "config/project.yaml"))["machines"]
    assert [host for host in hosts if host != "unknown" and host in text] == []


def test_the_records_start_empty(new_repo):
    tasks = _text(new_repo, "docs/tasks.md")
    assert _section(tasks, "Focus").startswith("1. ")
    assert [_section(tasks, h) for h in ("Active", "Blocked", "Completed")] == ["", "", ""]
    gaps = _text(new_repo, "docs/gaps.md")
    assert gaps.count("\n| G") == 1 and f"| {date.today().isoformat()} | open |" in gaps


def test_the_new_repo_has_its_own_orientation_files(new_repo):
    for name in ("README.md", "CONTEXT.md", "docs/design/pillars.md", "docs/design/roadmap.md", ".env.example"):
        assert _text(new_repo, name).strip()
    assert _text(new_repo, "README.md").startswith("# my_new_tool")
    assert "doctrine" not in _text(new_repo, "CONTEXT.md")


def test_the_dependencies_are_the_ones_the_travelling_code_uses(new_repo):
    project = tomllib.loads(_text(new_repo, "pyproject.toml"))["project"]
    hub = tomllib.loads(_text(ROOT, "pyproject.toml"))["project"]
    assert project["name"] == "my_new_tool"
    assert list(project["optional-dependencies"]) == ["dev"]
    assert set(project["dependencies"]) == {d for d in hub["dependencies"] if not d.startswith("numpy")}
    dev = [d for d in hub["optional-dependencies"]["dev"] if not d.startswith("matplotlib")]
    assert project["optional-dependencies"]["dev"] == dev


def test_list_names_every_seeded_file_and_writes_nothing(new_repo, tmp_path):
    result = subprocess.run([sys.executable, str(SCRIPT), "--list"], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    written = sorted(name.replace("my_new_tool", "<package>") for name in _files(new_repo))
    assert result.stdout.splitlines() == written
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("arguments", [[], ["--list", "somewhere"]])
def test_it_wants_a_destination_or_list_and_not_both(arguments):
    assert _run(*arguments).returncode == 2


def test_success_prints_what_to_run_next(tmp_path):
    result = _run(str(tmp_path / "a folder" / "tool"))
    assert result.returncode == 0, result.stderr
    commands = [line.strip() for line in result.stdout.splitlines()]
    expected = [
        f"cd '{tmp_path / 'a folder' / 'tool'}'",
        "git init -b main",
        "git add .",
        'git commit -m "[infra] Start from the tacsop seed"',
        "uv venv --managed-python --python 3.12",
        'uv pip install --python .venv -e ".[dev]"',
        ".venv/bin/pytest",
    ]
    assert [line for line in commands if line in expected] == expected


def test_the_living_docs_name_no_missing_file(new_repo):
    result = subprocess.run(["bash", "-c", _file_pass()], cwd=new_repo, capture_output=True, text=True)
    assert result.stdout == ""


def test_no_seeded_file_points_into_a_workflow_folder(new_repo):
    # The plugin holds these; in the new repo such a path opens nothing.
    held = re.compile(r"\.claude/(?:skills|commands|agents|teams|hooks|README)")
    found = [f"{name}:{n}" for name, path in _files(new_repo).items()
             for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if held.search(line)]
    assert [f for f in found if not f.startswith("tests/unit/test_gaps.py")] == []  # it skips without them


# Paths the plugin's text names that a seeded repo does not have, and why that is right.
NOT_SEEDED = {
    "docs/adr/": "made with the first decision record",
    "docs/adr/ADR-FORMAT.md": "read from the plugin",
    "docs/plans/": "made with the first plan",
    "docs/plans/CONOP-FORMAT.md": "read from the plugin",
    "docs/plans/OPORD-FORMAT.md": "read from the plugin",
    "docs/session-doc-format.md": "read from the plugin",
    "docs/design/filter.md": "a file name inside a code example",
    "docs/design/hold/": "gitignored scratch space, made when someone first needs it",
    "docs/doctrine-updates.md": "the hub's changelog for its copy channel",
    "docs/propagation-protocol.md": "the hub's copy channel; a plugin consumer has none",
    "docs/plans/20260813_kb_graph_traversal_proposal.md": "a hub record, cited as a skill's source",
    "docs/plans/20261122_display_skill_improvement_proposal.md": "a hub record, cited as a skill's source",
    "docs/plans/conop_compass_scoring.md": "an invented name in a review example",
    "docs/reviews/20260519_pass4_enforcement_grill.md": "a hub record, cited as a skill's source",
    "docs/reviews/20260519_pass4_enforcement_maut.md": "a hub record, cited as a skill's source",
    "docs/reviews/20261122_display_skill_second_review.md": "a hub record, cited as a skill's source",
    "docs/tasks-completed.md": "optional: the commands read it where a repo keeps one",
    "docs/tasks-parked.md": "optional: the commands read it where a repo keeps one",
    "scripts/": "the new repo has no script yet; the text names the folder scripts would go in",
    "scripts/setup.sh": "an example script name in the venv skill",
    "scripts/propagate_doctrine.py": "a hub script, cited as an example of testing one",
}


def _named_paths() -> dict[str, set[str]]:
    """Each docs/, config/ or scripts/ path the shipped text names, with the files that name it."""
    pattern = re.compile(r"(?<![\w/.-])(?:\.\.?/)*((?:docs|config|scripts)/[\w./<>*{}\[\]-]*)")
    named: dict[str, set[str]] = {}
    for source in shipped_files():
        if source.parent.name == "configuration-management":
            continue  # it teaches with an invented config/ tree, and names no real file
        for found in pattern.findall(source.read_text(encoding="utf-8")):
            path = found.rstrip("*].")  # markdown bold, a tag's bracket, a full stop
            if not re.search(r"[<>*{}]|NNNN|YYYY", path):
                named.setdefault(path, set()).add(source.relative_to(ROOT).as_posix())
    return named


def test_every_path_the_shipped_text_names_is_seeded_or_excused(new_repo):
    missing = {p: sorted(by) for p, by in _named_paths().items() if p not in NOT_SEEDED and not (new_repo / p).exists()}
    assert missing == {}


def test_every_excused_path_is_still_named():
    assert sorted(set(NOT_SEEDED) - set(_named_paths())) == []
