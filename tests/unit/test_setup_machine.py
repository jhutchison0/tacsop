"""scripts/setup_machine.sh gives a machine one `sop` install, off by default, that follows `stable`.

A stand-in `claude` keeps the two files the real one keeps, as seen on Claude Code 2.1.355 on 2026-12-25:
`disable` fails when the plugin is already off, and a project-scope `uninstall` deletes the repo's own
"on" line and reformats the file.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.shipped import ROOT
from tests.unit.test_permission_rules import ASK

pytestmark = pytest.mark.skipif(shutil.which("jq") is None, reason="needs jq")

CLAUDE = r"""#!/bin/bash
echo "$PWD: $*" >> "$LOG"
[ "$*" != "${FAIL:-}" ] || { echo "stand-in: $* failed" >&2; exit 1; }
c=$CLAUDE_CONFIG_DIR; s=$c/settings.json; i=$c/plugins/installed_plugins.json
edit() { local out; out=$(jq "${@:2}" "$1") && printf '%s\n' "$out" > "$1"; }
[ -f "$s" ] || echo '{}' > "$s"
case "$*" in
  "plugin marketplace add jhutchison0/tacsop#stable")
    jq -e '.extraKnownMarketplaces.tacsop.source | . == null or .ref == "stable"' "$s" > /dev/null || { echo "source does not match its entry" >&2; exit 1; }
    edit "$s" '.extraKnownMarketplaces.tacsop.source = {repo: "jhutchison0/tacsop", ref: "stable"}' ;;
  "plugin install sop@tacsop --scope user")
    mkdir -p "$c/plugins"; [ -f "$i" ] || echo '{"plugins": {}}' > "$i"
    edit "$i" '.plugins["sop@tacsop"] |= ((. // [] | map(select(.scope != "user"))) + [{scope: "user", version: "abc"}])'
    edit "$s" '.enabledPlugins["sop@tacsop"] = true' ;;
  "plugin disable sop@tacsop --scope user") jq -e '.enabledPlugins["sop@tacsop"]' "$s" > /dev/null && edit "$s" '.enabledPlugins["sop@tacsop"] = false' ;;
  "plugin uninstall sop@tacsop --scope project"|"plugin uninstall sop@tacsop --scope local")
    f=.claude/settings.json; [ "$5" = project ] || f=.claude/settings.local.json
    edit "$i" --arg p "$PWD" --arg s "$5" '.plugins["sop@tacsop"] |= map(select(.projectPath != $p or .scope != $s))'
    [ ! -f "$f" ] || edit "$f" 'del(.enabledPlugins["sop@tacsop"])' ;;
  *) echo "unexpected: $*" >&2; exit 9 ;;
esac
"""


@pytest.fixture
def machine(tmp_path):
    """Run the script against a config folder of its own; returns (run, config folder)."""
    config = tmp_path / "config"
    (config / "plugins").mkdir(parents=True)
    tools = tmp_path / "bin"
    tools.mkdir()
    (tools / "claude").write_text(CLAUDE)
    (tools / "claude").chmod(0o755)
    env = os.environ | {"PATH": f"{tools}:{os.environ['PATH']}", "CLAUDE_CONFIG_DIR": str(config), "LOG": str(tmp_path / "log"), "TMPDIR": str(tmp_path / "tmp")}
    (tmp_path / "tmp").mkdir()

    def run(fail=""):
        return subprocess.run(["bash", str(ROOT / "scripts" / "setup_machine.sh")], env=env | {"FAIL": fail}, cwd=tmp_path, capture_output=True, text=True)

    return run, config


def _read(path: Path) -> dict:
    return json.loads(path.read_text())


def _installs(config: Path) -> list[dict]:
    return _read(config / "plugins" / "installed_plugins.json")["plugins"]["sop@tacsop"]


def test_a_new_machine_gets_one_install_off_by_default_that_updates_itself(machine):
    run, config = machine
    result = run()
    assert result.returncode == 0, result.stderr
    settings = _read(config / "settings.json")
    assert settings["enabledPlugins"] == {"sop@tacsop": False}
    source = settings["extraKnownMarketplaces"]["tacsop"]
    assert (source["source"]["ref"], source["autoUpdate"]) == ("stable", True)
    assert [entry["scope"] for entry in _installs(config)] == ["user"]


def test_a_machine_asks_before_what_the_hub_asks_before_and_keeps_its_own_settings(machine):
    run, config = machine
    (config / "settings.json").write_text(json.dumps({"model": "x", "permissions": {"allow": ["Read"], "ask": ["Bash(own*)", ASK[0]]}}))
    assert run().returncode == 0
    settings = _read(config / "settings.json")
    assert settings["model"] == "x" and settings["permissions"]["allow"] == ["Read"]
    assert settings["permissions"]["ask"] == ["Bash(own*)", *ASK]


def test_a_second_run_changes_nothing(machine):
    run, config = machine
    assert run().returncode == 0
    first = (config / "settings.json").read_text()
    assert run().returncode == 0
    assert (config / "settings.json").read_text() == first


def test_a_linked_settings_file_stays_a_link(machine, tmp_path):
    run, config = machine
    (tmp_path / "dotfile.json").write_text("{}")
    (config / "settings.json").symlink_to(tmp_path / "dotfile.json")
    assert run().returncode == 0
    assert (config / "settings.json").is_symlink() and _read(tmp_path / "dotfile.json")["permissions"]["ask"] == ASK


MINE = '{ "enabledPlugins": {"sop@tacsop": true},   "env": {} }\n'


def _old_installs(config: Path, *installs: tuple[str, Path]) -> None:
    entries = [{"scope": scope, "projectPath": str(repo)} for scope, repo in installs]
    (config / "plugins" / "installed_plugins.json").write_text(json.dumps({"plugins": {"sop@tacsop": entries}}))


def _repo(path: Path, **files: str) -> Path:
    (path / ".claude").mkdir(parents=True)
    for name, text in files.items():
        (path / ".claude" / f"{name.replace('_', '.')}.json").write_text(text)
    return path


def test_installs_made_per_repo_go_and_each_repo_file_stays_byte_for_byte(machine, tmp_path):
    # A leftover one wins over the machine's install and never updates.
    run, config = machine
    shared, own, bare = _repo(tmp_path / "a repo", settings=MINE), _repo(tmp_path / "b", settings_local=MINE), _repo(tmp_path / "c")
    _old_installs(config, ("project", shared), ("local", own), ("project", bare), ("project", tmp_path / "deleted"))
    result = run()
    assert result.returncode == 0, result.stderr
    assert [(entry["scope"], entry.get("projectPath")) for entry in _installs(config)] == [("project", str(tmp_path / "deleted")), ("user", None)]
    assert str(tmp_path / "deleted") in result.stdout and "user abc" in result.stdout
    files = {path: path.read_text() for repo in (shared, own, bare) for path in repo.rglob("*") if path.is_file()}
    assert files == {shared / ".claude/settings.json": MINE, own / ".claude/settings.local.json": MINE}
    assert not list((tmp_path / "tmp").iterdir())


@pytest.mark.parametrize("step", ["marketplace add jhutchison0/tacsop#stable", "install sop@tacsop --scope user",
                                  "disable sop@tacsop --scope user", "uninstall sop@tacsop --scope project"])
def test_a_step_that_fails_stops_it_and_loses_no_setting(machine, tmp_path, step):
    run, config = machine
    (config / "settings.json").write_text('{"model": "x"}')
    repo = _repo(tmp_path / "r", settings=MINE)
    _old_installs(config, ("project", repo))
    result = run(fail=f"plugin {step}")
    assert result.returncode != 0 and "stand-in" in result.stderr
    assert "Start a new" not in result.stdout
    assert _read(config / "settings.json")["model"] == "x" and (repo / ".claude" / "settings.json").read_text() == MINE
    if step.startswith("disable"):
        assert "on in every folder" in result.stderr


def test_an_entry_added_by_hand_with_no_branch_is_moved_to_stable(machine):
    run, config = machine
    (config / "settings.json").write_text('{"extraKnownMarketplaces": {"tacsop": {"source": {"repo": "jhutchison0/tacsop"}}}}')
    assert run().returncode == 0
    assert _read(config / "settings.json")["extraKnownMarketplaces"]["tacsop"]["source"]["ref"] == "stable"


def test_the_settings_as_they_were_before_the_first_run_are_kept(machine):
    run, config = machine
    (config / "settings.json").write_text('{"model": "x"}')
    assert (run().returncode, run().returncode) == (0, 0)
    assert (config / "settings.json.before-sop").read_text() == '{"model": "x"}'


def test_it_needs_both_tools(machine, tmp_path):
    result = subprocess.run(["/bin/bash", str(ROOT / "scripts" / "setup_machine.sh")], env={"PATH": str(tmp_path), "HOME": str(tmp_path)}, capture_output=True, text=True)
    assert result.returncode == 1 and "needs claude" in result.stderr


def test_settings_that_do_not_parse_stop_it_before_anything_is_installed(machine, tmp_path):
    run, config = machine
    (config / "settings.json").write_text("{ not json")
    result = run()
    assert result.returncode != 0 and "settings.json" in result.stderr
    assert (config / "settings.json").read_text() == "{ not json" and not (tmp_path / "log").exists()
