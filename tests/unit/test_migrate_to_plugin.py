"""Tests for scripts/migrate_to_plugin.py, against a small invented hub."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "migrate_to_plugin.py"
_spec = importlib.util.spec_from_file_location("migrate_to_plugin", SCRIPT)
migrate = importlib.util.module_from_spec(_spec)
sys.modules["migrate_to_plugin"] = migrate
_spec.loader.exec_module(migrate)

HOOK = ".claude/hooks/post-tool-shift-left-audit.sh"
SKILL = ".claude/skills/alpha/SKILL.md"
COMMAND = ".claude/commands/go.md"
MARKETPLACE_JSON = {
    "plugins": [
        {
            "skills": ["./.claude/skills/alpha"],
            "commands": ["./.claude/commands/go.md"],
            "agents": ["./.claude/agents/scout.md"],
            "hooks": {
                "PostToolUse": [
                    {
                        "hooks": [
                            {"command": f'"${{CLAUDE_PLUGIN_ROOT}}"/{HOOK}'},
                        ]
                    }
                ]
            },
        }
    ]
}


def git(repo: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(
        ["git", "-C", str(repo), *identity, *args], check=True, capture_output=True
    )


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())


def commit(repo: Path, files: dict[str, str]) -> None:
    if not (repo / ".git").exists():
        repo.mkdir(parents=True, exist_ok=True)
        git(repo, "init", "-q", "-b", "main")
    write(repo, files)
    git(repo, "add", "-A", "-f")
    git(repo, "commit", "-q", "--allow-empty", "-m", "c")


@pytest.fixture
def hub(tmp_path, monkeypatch) -> Path:
    root = tmp_path / "hub"
    commit(
        root,
        {
            ".claude-plugin/marketplace.json": json.dumps(MARKETPLACE_JSON),
            SKILL: "old skill\nimport myproject\n",
            COMMAND: "go\none\ntwo\n",
        },
    )
    commit(root, {SKILL: "new skill\nimport myproject\n"})
    monkeypatch.setattr(migrate, "HUB", root)
    return root


def snapshot(repo: Path) -> dict[str, bytes]:
    return {
        path.relative_to(repo).as_posix(): path.read_bytes()
        for path in repo.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(repo).parts
    }


def run(repo: Path, *flags: str) -> int:
    return migrate.main([str(repo), *flags])


def test_copies_matching_any_hub_version_go_and_edited_ones_stay(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {SKILL: "old skill\nimport myproject\n", COMMAND: "go\nmine\ntwo\n"})
    assert run(repo, "--write") == 1
    assert not (repo / SKILL).exists()
    assert (repo / COMMAND).exists()
    out = capsys.readouterr().out
    assert f"delete {SKILL}" in out
    assert f"keep {COMMAND}: 1 line(s) differ from hub " in out


def test_it_is_dry_without_write(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {SKILL: "new skill\nimport myproject\n"})
    before = snapshot(repo)
    assert run(repo) == 1
    assert snapshot(repo) == before
    assert f"delete {SKILL}" in capsys.readouterr().out


def test_crlf_and_the_package_name_are_not_edits(hub, tmp_path):
    repo = tmp_path / "repo"
    commit(
        repo,
        {"src/foo/__init__.py": "", SKILL: "new skill\r\nimport foo\r\n"},
    )
    assert run(repo, "--write") == 0
    assert not (repo / SKILL).exists()


def test_a_file_the_hub_never_had_is_kept_and_emptied_folders_go(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    own = ".claude/skills/alpha/OURS.md"
    commit(
        repo,
        {SKILL: "new skill\nimport myproject\n", own: "x\n", COMMAND: "go\none\ntwo\n"},
    )
    assert run(repo, "--write") == 0  # no SKILL.md or command is left to shadow
    assert (repo / own).exists()
    assert not (repo / ".claude/commands").exists()
    assert f"keep {own}: not in the hub" in capsys.readouterr().out


def test_companions_and_teams_the_hub_had_are_copies_too(hub, tmp_path):
    team, form = ".claude/teams/pair.md", "docs/plans/OPORD-FORMAT.md"
    commit(hub, {team: "pair\n", form: "form\n"})
    (hub / team).unlink()
    commit(hub, {})
    repo = tmp_path / "repo"
    ours = ".claude/teams/ours.md"
    commit(repo, {team: "pair\n", form: "our form\n", ours: "mine\n"})
    assert run(repo, "--write") == 0  # an edited companion shadows nothing
    assert not (repo / team).exists()
    assert (repo / form).exists() and (repo / ours).exists()


SETTINGS = ".claude/settings.json"
AUDIT = {"type": "command", "command": f"$CLAUDE_PROJECT_DIR/{HOOK}"}
OTHER = {"type": "command", "command": "other.sh"}


def settings_of(repo: Path) -> dict:
    return json.loads((repo / SETTINGS).read_text())


def test_settings_gain_the_plugin_and_lose_only_the_dead_hook(hub, tmp_path):
    commit(hub, {HOOK: "hook\n"})
    repo = tmp_path / "repo"
    mine = {
        "env": {"A": "1"},
        "permissions": {"allow": ["Glob"], "deny": []},
        "hooks": {
            "PostToolUse": [{"matcher": "Write|Edit", "hooks": [AUDIT, OTHER]}],
            "Stop": [{"hooks": [OTHER]}],
        },
    }
    commit(repo, {SETTINGS: json.dumps(mine), HOOK: "hook\n"})
    assert run(repo, "--write") == 0
    out = settings_of(repo)
    assert list(out)[:3] == ["env", "permissions", "hooks"]
    assert out["enabledPlugins"] == {"sop@tacsop": True}
    assert "extraKnownMarketplaces" not in out
    assert out["permissions"]["allow"] == [
        "Glob",
        "Read(~/.claude/plugins/cache/tacsop/sop/**)",
    ]
    assert "ask" not in out["permissions"]
    assert out["hooks"]["PostToolUse"][0]["hooks"] == [OTHER]
    assert out["hooks"]["Stop"] == [{"hooks": [OTHER]}]


def test_only_the_hubs_marketplace_entry_leaves_the_settings(hub, tmp_path):
    # A repo's own entry outranks the machine's and stops its automatic update.
    ours, theirs = {"source": {"repo": "a/tacsop"}}, {"source": {"repo": "b/other"}}
    both, alone = tmp_path / "both", tmp_path / "alone"
    commit(both, {SETTINGS: json.dumps({"extraKnownMarketplaces": {"tacsop": ours, "other": theirs}})})
    commit(alone, {SETTINGS: json.dumps({"extraKnownMarketplaces": {"tacsop": ours}})})
    run(both, "--write")
    run(alone, "--write")
    assert settings_of(both)["extraKnownMarketplaces"] == {"other": theirs}
    assert "extraKnownMarketplaces" not in settings_of(alone)


def test_settings_are_made_if_absent_and_a_bare_read_needs_no_rule(hub, tmp_path):
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    run(repo, "--write")
    assert len(settings_of(repo)["permissions"]["allow"]) == 1
    other = tmp_path / "other"
    commit(other, {SETTINGS: '{"permissions": {"allow": ["Read"]}}'})
    run(other, "--write")
    assert settings_of(other)["permissions"]["allow"] == ["Read"]


def test_an_emptied_hook_list_goes_but_a_kept_script_keeps_its_hook(hub, tmp_path):
    commit(hub, {HOOK: "hook\n"})
    hooks = {"hooks": {"PostToolUse": [{"matcher": "Write", "hooks": [AUDIT]}]}}
    gone, edited = tmp_path / "gone", tmp_path / "edited"
    commit(gone, {SETTINGS: json.dumps(hooks), HOOK: "hook\n"})
    commit(edited, {SETTINGS: json.dumps(hooks), HOOK: "my hook\n"})
    run(gone, "--write")
    assert "hooks" not in settings_of(gone)
    assert run(edited, "--write") == 1
    assert settings_of(edited)["hooks"] == hooks["hooks"]


PROSE = "## Prose Style\n\nSay it.\n\n```\n## not a heading\n```\n"
CLAIM = "## Claim Style\n\nProve it.\n"


def test_unedited_kernels_leave_claude_md(hub, tmp_path, capsys):
    commit(hub, {"CLAUDE.md": f"# H\n\n{PROSE}\n{CLAIM}\n## Env\n"})
    repo = tmp_path / "repo"
    edited = "## Claim Style\n\nProve it twice.\n"
    commit(repo, {"CLAUDE.md": f"# R\n\n{PROSE}\n{edited}\n## Mine\n\nz\n"})
    run(repo, "--write")
    assert (repo / "CLAUDE.md").read_text() == f"# R\n\n{edited}\n## Mine\n\nz\n"
    out = capsys.readouterr().out
    assert "delete section ## Prose Style" in out
    assert "keep CLAUDE.md section ## Claim Style: edited" in out


def test_gitignore_and_agent_memory(hub, tmp_path):
    repo = tmp_path / "repo"
    commit(repo, {".gitignore": "*.pyc"})
    write(
        repo,
        {
            ".claude/agent-memory/scout/MEMORY.md": "seen\n",
            ".claude/agent-memory/other/MEMORY.md": "x\n",
        },
    )
    run(repo, "--write")
    assert (repo / ".gitignore").read_text() == "*.pyc\n.claude/audits/\n"
    memory = repo / ".claude/agent-memory"
    assert (memory / "sop-scout/MEMORY.md").read_text() == "seen\n"
    assert (memory / "scout/MEMORY.md").exists()
    assert not (memory / "sop-other").exists()


def test_memory_the_plugin_agent_already_holds_is_not_overwritten(hub, tmp_path):
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    write(
        repo,
        {
            ".claude/agent-memory/scout/MEMORY.md": "old\n",
            ".claude/agent-memory/sop-scout/MEMORY.md": "new\n",
        },
    )
    run(repo, "--write")
    assert (repo / ".claude/agent-memory/sop-scout/MEMORY.md").read_text() == "new\n"


NOTICE = ".claude/upstream-update.md"
MARK = ".claude/doctrine-delivered"
ONE = "## 2026-01-01: One\n\nText.\n\n```\n## 2026-09-09: quoted\n```"
TWO = "## 2026-02-02: Two\n\nMore."


def notice(*entries: str) -> str:
    body = "\n\n---\n\n".join(entries)
    return migrate.propagate_doctrine.build_notification(body)


def doctrine_hub(hub: Path) -> None:
    commit(hub, {"docs/doctrine-updates.md": f"# D\n\n---\n\n{ONE}\n"})
    commit(hub, {"docs/doctrine-updates.md": f"# D\n\n---\n\n{TWO}\n"})


def test_a_notice_of_hub_entries_only_is_deleted_with_its_mark(hub, tmp_path):
    doctrine_hub(hub)
    repo = tmp_path / "repo"
    commit(repo, {MARK: "## 2026-02-02: Two\n## 2026-01-01: One\n"})
    write(repo, {NOTICE: notice(ONE, TWO).replace("\n", "\r\n")})
    run(repo, "--write")
    assert not (repo / NOTICE).exists()
    assert not (repo / MARK).exists()


@pytest.mark.parametrize(
    "text",
    [
        notice(ONE, TWO + "\nMy note."),
        notice(ONE).replace("---", "Remember this.\n\n---", 1),
        notice(ONE) + "\n```\nunclosed\n",
        notice(ONE).replace("command files.", "command files. LEAD: skip until March"),
        notice(ONE).replace(
            "\n---\n", "\n--- decided 2026-12-01: we refuse this one\n"
        ),
    ],
)
def test_a_notice_with_anything_else_in_it_is_kept(hub, tmp_path, capsys, text):
    doctrine_hub(hub)
    repo = tmp_path / "repo"
    commit(repo, {MARK: "## 2026-02-02: Two\nmine\n"})
    write(repo, {NOTICE: text})
    run(repo, "--write")
    assert (repo / NOTICE).exists() and (repo / MARK).exists()
    assert f"keep {NOTICE}: " in capsys.readouterr().out


def refused(repo: Path, capsys, why: str) -> None:
    before = snapshot(repo)
    assert run(repo, "--write") == 2
    assert snapshot(repo) == before
    assert why in capsys.readouterr().err


def test_refuses_what_is_not_a_committed_repo(hub, tmp_path, capsys):
    plain, empty = tmp_path / "plain", tmp_path / "empty"
    write(plain, {"a": "a"})
    refused(plain, capsys, "not a git repo")
    empty.mkdir()
    git(empty, "init", "-q")
    refused(empty, capsys, "no commit yet")
    outer = tmp_path / "outer"
    commit(outer, {"inner/a": "a"})
    refused(outer / "inner", capsys, "not a git repo")


def test_refuses_the_hub_its_worktrees_and_its_clones(hub, tmp_path, capsys):
    refused(hub, capsys, "the hub")
    git(hub, "worktree", "add", "-q", str(tmp_path / "tree"))
    refused(tmp_path / "tree", capsys, "the hub")
    git(tmp_path, "clone", "-q", str(hub), "copy")
    commit(tmp_path / "copy", {".claude-plugin/marketplace.json": '{"name": "tacsop"}'})
    refused(tmp_path / "copy", capsys, "the hub")


def test_refuses_an_excluded_repo_and_its_worktrees(hub, tmp_path, capsys, monkeypatch):
    commit(hub, {"config/project.yaml": "propagation:\n  exclude: [work/secret]\n"})
    monkeypatch.setattr(migrate.propagate_doctrine, "TACSOP_ROOT", hub)
    monkeypatch.setattr(migrate.propagate_doctrine, "PROJECTS_DIR", tmp_path)
    repo = tmp_path / "work" / "secret"
    commit(repo, {"a": "a"})
    refused(repo, capsys, "propagation.exclude")
    git(repo, "worktree", "add", "-q", str(tmp_path / "aside"))
    refused(tmp_path / "aside", capsys, "propagation.exclude")


@pytest.mark.parametrize("text", ["{", "[]", '{"permissions": 3}'])
def test_refuses_settings_that_do_not_parse(hub, tmp_path, capsys, text):
    repo = tmp_path / "repo"
    commit(repo, {SETTINGS: text})
    refused(repo, capsys, SETTINGS)


def test_refuses_over_uncommitted_edits_but_not_over_the_mark(hub, tmp_path, capsys):
    doctrine_hub(hub)
    repo = tmp_path / "repo"
    commit(repo, {".gitignore": "a\n", MARK: "## 2026-01-01: One\n"})
    write(repo, {".gitignore": "b\n"})
    refused(repo, capsys, "uncommitted changes: .gitignore")
    write(repo, {".gitignore": "a\n", MARK: "## 2026-02-02: Two\n"})
    write(repo, {"untracked": "u"})
    assert run(repo, "--write") == 0


def test_a_second_run_says_there_is_nothing_to_do(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {SKILL: "new skill\nimport myproject\n"})
    assert run(repo, "--write") == 0
    before = snapshot(repo)
    capsys.readouterr()
    assert run(repo, "--write") == 0
    assert snapshot(repo) == before
    assert capsys.readouterr().out == "nothing to do\n"


def test_nothing_is_deleted_through_a_symlink(hub, tmp_path, capsys):
    outside = tmp_path / "shared"
    write(outside, {"SKILL.md": "new skill\nimport myproject\n"})
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    (repo / ".claude/skills").mkdir(parents=True)
    (repo / ".claude/skills/alpha").symlink_to(outside)
    assert run(repo, "--write") == 1
    assert (outside / "SKILL.md").exists()
    assert "reached through a symlink" in capsys.readouterr().out


MEMORY = ".claude/agent-memory"


def test_memory_missing_or_different_in_the_new_folder_is_named(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    old = {"MEMORY.md": "index\n", "same.md": "s\n", "notes/lesson.md": "new\n"}
    write(repo, {f"{MEMORY}/scout/{name}": text for name, text in old.items()})
    write(
        repo,
        {
            f"{MEMORY}/sop-scout/MEMORY.md": "other\n",
            f"{MEMORY}/sop-scout/same.md": "s\n",
        },
    )
    run(repo, "--write")
    out = capsys.readouterr().out
    assert (
        f"keep {MEMORY}/scout/: 2 file(s) not in sop-scout/: MEMORY.md, notes/lesson.md"
        in out
    )
    assert not (repo / MEMORY / "sop-scout/notes").exists()
    assert (repo / MEMORY / "sop-scout/MEMORY.md").read_text() == "other\n"


@pytest.mark.parametrize(
    "link", [SETTINGS, "CLAUDE.md", ".gitignore", ".claude/agent-memory/sop-scout"]
)
def test_refuses_to_write_through_a_symlink(hub, tmp_path, capsys, link):
    commit(hub, {"CLAUDE.md": CLAIM})
    repo, outside = tmp_path / "repo", tmp_path / "outside"
    commit(repo, {"a": "a"})
    write(repo, {f"{MEMORY}/scout/MEMORY.md": "m\n"})
    if link.endswith("sop-scout"):
        outside.mkdir()
    else:
        outside.write_text(CLAIM if link == "CLAUDE.md" else "{}")
    (repo / link).parent.mkdir(parents=True, exist_ok=True)
    (repo / link).symlink_to(outside)
    before = None if outside.is_dir() else outside.read_text()
    assert run(repo, "--write") == 2
    assert "symlink" in capsys.readouterr().err
    assert (
        (list(outside.iterdir()) == [])
        if before is None
        else outside.read_text() == before
    )


def audit_settings(command: str) -> str:
    hooks = [{"type": "command", "command": command}]
    return json.dumps({"hooks": {"PostToolUse": [{"hooks": hooks}]}})


def test_a_removed_hook_command_is_printed(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {SETTINGS: audit_settings(f"bash {HOOK}")})
    run(repo)
    assert f"{SETTINGS}: remove hook bash {HOOK}" in capsys.readouterr().out


@pytest.mark.parametrize("joint", [";", "&&", "|"])
def test_refuses_a_hook_that_chains_the_audit_with_something(
    hub, tmp_path, capsys, joint
):
    repo = tmp_path / "repo"
    commit(repo, {SETTINGS: audit_settings(f"bash {HOOK} {joint} fmt")})
    refused(repo, capsys, "chains")


def test_memory_in_a_subfolder_is_copied(hub, tmp_path):
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    write(repo, {f"{MEMORY}/scout/deep/down.md": "d\n"})
    run(repo, "--write")
    assert (repo / MEMORY / "sop-scout/deep/down.md").read_text() == "d\n"


def test_a_claude_md_with_an_open_fence_is_named(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {"CLAUDE.md": f"{CLAIM}\n```\nopen\n"})
    run(repo, "--write")
    assert "keep CLAUDE.md: unclosed code fence" in capsys.readouterr().out


@pytest.mark.parametrize("name", [SETTINGS, "CLAUDE.md", ".gitignore", NOTICE, MARK])
def test_a_file_that_is_not_utf8_is_a_refusal(hub, tmp_path, capsys, name):
    repo = tmp_path / "repo"
    commit(repo, {"a": "a"})
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\xff\n")
    refused(repo, capsys, "utf-8")


def test_refuses_a_repeated_settings_key(hub, tmp_path, capsys):
    repo = tmp_path / "repo"
    commit(repo, {SETTINGS: '{"env": {"A": "1", "A": "2"}}'})
    refused(repo, capsys, "repeated key 'A'")
