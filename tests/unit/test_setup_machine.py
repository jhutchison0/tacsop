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
c=$CLAUDE_CONFIG_DIR; s=$c/settings.json; i=$c/plugins/installed_plugins.json
edit() { local out; out=$(jq "${@:2}" "$1") && printf '%s\n' "$out" > "$1"; }
[ -f "$s" ] || echo '{}' > "$s"
case "$*" in
  "plugin marketplace add jhutchison0/tacsop#stable") edit "$s" '.extraKnownMarketplaces.tacsop.source = {repo: "jhutchison0/tacsop", ref: "stable"}' ;;
  "plugin install sop@tacsop --scope user")
    mkdir -p "$c/plugins"; [ -f "$i" ] || echo '{"plugins": {}}' > "$i"
    edit "$i" '.plugins["sop@tacsop"] |= ((. // [] | map(select(.scope != "user"))) + [{scope: "user", version: "abc"}])'
    edit "$s" '.enabledPlugins["sop@tacsop"] = true' ;;
  "plugin disable sop@tacsop --scope user") jq -e '.enabledPlugins["sop@tacsop"]' "$s" > /dev/null && edit "$s" '.enabledPlugins["sop@tacsop"] = false' ;;
  "plugin uninstall sop@tacsop --scope project")
    edit "$i" --arg p "$PWD" '.plugins["sop@tacsop"] |= map(select(.projectPath != $p))'
    edit .claude/settings.json 'del(.enabledPlugins["sop@tacsop"])' ;;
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
    env = os.environ | {"PATH": f"{tools}:{os.environ['PATH']}", "CLAUDE_CONFIG_DIR": str(config), "LOG": str(tmp_path / "log")}

    def run():
        return subprocess.run(["bash", str(ROOT / "scripts" / "setup_machine.sh")], env=env, cwd=tmp_path, capture_output=True, text=True)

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


def test_installs_made_per_repo_go_and_each_repo_file_stays_byte_for_byte(machine, tmp_path):
    # A leftover one wins over the machine's install and never updates.
    run, config = machine
    mine = '{ "enabledPlugins": {"sop@tacsop": true},   "env": {} }\n'
    repos = [tmp_path / "a repo", tmp_path / "b"]
    for repo in repos:
        (repo / ".claude").mkdir(parents=True)
        (repo / ".claude" / "settings.json").write_text(mine)
    gone = {"scope": "project", "projectPath": str(tmp_path / "deleted")}
    entries = [{"scope": "project", "projectPath": str(repo)} for repo in repos]
    (config / "plugins" / "installed_plugins.json").write_text(json.dumps({"plugins": {"sop@tacsop": [*entries, gone]}}))
    result = run()
    assert result.returncode == 0, result.stderr
    assert [entry for entry in _installs(config) if entry != gone] == [{"scope": "user", "version": "abc"}]
    assert [(repo / ".claude" / "settings.json").read_text() for repo in repos] == [mine, mine]
    assert not [path for repo in repos for path in repo.rglob("*") if path.is_file() and path.name != "settings.json"]


def test_settings_that_do_not_parse_stop_it_before_anything_is_installed(machine, tmp_path):
    run, config = machine
    (config / "settings.json").write_text("{ not json")
    result = run()
    assert result.returncode != 0 and "settings.json" in result.stderr
    assert (config / "settings.json").read_text() == "{ not json" and not (tmp_path / "log").exists()
