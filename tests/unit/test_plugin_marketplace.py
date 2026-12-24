"""The `sop` plugin entry points at things that exist, and its kernel hook sends the kernels.

`claude plugin validate` passes on a path that does not exist and on broken
frontmatter, so these tests open every listed file themselves.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from tests.shipped import ROOT, plugin, shipped_skills

KERNEL_HEADINGS = ["## Prose Style", "## Figure Style", "## Claim Style", "## Picture Style"]
KERNEL_HOOK = ROOT / ".claude" / "hooks" / "session-start-kernels.sh"
KERNEL_EVENTS = ["SessionStart", "SubagentStart"]

ENTRY = plugin()
LISTED = ENTRY["skills"] + ENTRY["commands"] + ENTRY["agents"]
HOOK_COMMANDS = [
    (event, hook["command"])
    for event, groups in ENTRY["hooks"].items()
    for group in groups
    for hook in group["hooks"]
]

needs_jq = pytest.mark.skipif(shutil.which("jq") is None, reason="the hook needs jq on PATH")


def _frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    return yaml.safe_load(text.split("\n---\n", 1)[0][4:])


def _assert_described(data: dict | None, path: str) -> None:
    assert isinstance(data, dict), f"{path} has no frontmatter mapping"
    description = data.get("description")
    assert isinstance(description, str) and description.strip(), f"{path} has no description"


def kernel_text() -> str:
    """The four kernel sections of the hub's CLAUDE.md, in file order."""
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    sections = [
        part for part in re.split(r"(?m)^(?=## )", text)
        if part.split("\n", 1)[0] in KERNEL_HEADINGS
    ]
    assert len(sections) == len(KERNEL_HEADINGS), "CLAUDE.md lacks a kernel heading"
    return "".join(sections).rstrip("\n")


# The listed paths


@pytest.mark.parametrize("path", LISTED)
def test_listed_path_is_relative_and_exists(path):
    assert path.startswith("./")
    assert (ROOT / path).exists(), f"{path} does not exist"


@pytest.mark.parametrize("path", ENTRY["skills"], ids=shipped_skills())
def test_listed_skill_has_a_described_skill_md(path):
    skill = ROOT / path / "SKILL.md"
    assert skill.is_file(), f"{path} holds no SKILL.md"
    _assert_described(_frontmatter(skill), path)


@pytest.mark.parametrize("path", ENTRY["agents"], ids=[Path(p).stem for p in ENTRY["agents"]])
def test_listed_agent_is_described(path):
    _assert_described(_frontmatter(ROOT / path), path)


@pytest.mark.parametrize("path", ENTRY["commands"], ids=[Path(p).stem for p in ENTRY["commands"]])
def test_listed_command_is_described(path):
    """From a plugin, the model's list omits a command with no description, and it cannot run what it cannot see."""
    _assert_described(_frontmatter(ROOT / path), path)


def test_only_the_user_starts_session_end():
    assert _frontmatter(ROOT / ".claude/commands/session-end.md")["disable-model-invocation"] is True


# What ships, written out: each of these faults is silent for a consumer.

SKILLS = {
    "shift-left-testing", "verifying-claims", "maintaining-the-common-operating-picture",
    "using-topic-branches", "recording-architecture-decisions", "maintaining-project-context",
    "maintaining-ubiquitous-language", "traversing-the-knowledge-base", "writing-simple-and-direct",
    "designing-clear-data-displays", "python-venv-management", "configuration-management",
}


def test_the_skills_and_agents_are_the_ones_decided():
    assert set(shipped_skills()) == SKILLS
    assert {Path(p).stem for p in ENTRY["agents"]} == {"test-runner", "code-reviewer", "proposer", "python-prototyper"}


def test_the_commit_is_the_version():
    """A `version` would stop every update until someone changed it (ARMORY D3)."""
    assert ENTRY["source"] == "./"
    assert "version" not in ENTRY
    assert not (ROOT / ".claude-plugin" / "plugin.json").exists()


def test_the_audit_hook_sees_every_write_and_edit():
    (group,) = ENTRY["hooks"]["PostToolUse"]
    assert group["matcher"] == "Write|Edit"
    assert [Path(hook["command"]).name for hook in group["hooks"]] == ["post-tool-shift-left-audit.sh"]


@pytest.mark.parametrize("event", KERNEL_EVENTS)
def test_the_kernels_reach_every_session_and_agent(event):
    assert [set(group) for group in ENTRY["hooks"][event]] == [{"hooks"}]  # no matcher, so no exception


def test_every_hub_command_is_listed():
    """A new hub command fails here until someone decides whether it ships."""
    commands = ROOT / ".claude" / "commands"
    on_disk = {f"./{p.relative_to(ROOT).as_posix()}" for p in commands.rglob("*.md")}
    assert set(ENTRY["commands"]) == on_disk


def test_no_listed_skill_is_a_draft():
    framework = (ROOT / ".claude" / "skills" / "SKILLS_FRAMEWORK.md").read_text(encoding="utf-8")
    section = framework.split("\n## Level 0 Drafts\n", 1)[1].split("\n## ", 1)[0]
    drafts = re.findall(r"(?m)^### (\S+) \(directory form, draft\)$", section)
    assert drafts, "no draft heading parsed, so this test would pass on anything"
    assert set(drafts).isdisjoint(shipped_skills())


# The registered hooks


@pytest.mark.parametrize("event,command", HOOK_COMMANDS, ids=[e for e, _ in HOOK_COMMANDS])
def test_registered_hook_script_exists_and_is_executable(event, command):
    prefix = '"${CLAUDE_PLUGIN_ROOT}"/'
    assert command.startswith(prefix), f"{event}: {command}"
    script = ROOT / command.removeprefix(prefix)
    assert script.is_file(), f"{script.relative_to(ROOT)} does not exist"
    assert os.access(script, os.X_OK), f"{script.relative_to(ROOT)} is not executable"


def test_git_records_every_hook_as_executable():
    """A consumer gets git's mode, not this checkout's: with core.fileMode off, chmod alone never lands."""
    listing = subprocess.run(["git", "ls-files", "-s", ".claude/hooks"], cwd=ROOT, capture_output=True, text=True)
    if listing.returncode or not listing.stdout:
        pytest.skip("not a git checkout that tracks the hooks")
    assert [line for line in listing.stdout.splitlines() if not line.startswith("100755 ")] == []


@pytest.mark.parametrize("event", KERNEL_EVENTS)
def test_kernel_hook_is_registered_for(event):
    assert any(e == event and KERNEL_HOOK.name in c for e, c in HOOK_COMMANDS)


def test_the_hub_does_not_register_the_kernel_hook():
    """The hub loads its own CLAUDE.md, so the hook would send the kernels twice."""
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert KERNEL_HOOK.name not in json.dumps(settings.get("hooks", {}))


# The kernel hook


def _run_kernel_hook(event: str, plugin_root: Path | None, cwd: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_ROOT"}
    if plugin_root is not None:
        env["CLAUDE_PLUGIN_ROOT"] = str(plugin_root)
    return subprocess.run(
        ["bash", str(KERNEL_HOOK)],
        input=json.dumps({"hook_event_name": event}),
        text=True,
        capture_output=True,
        env=env,
        cwd=cwd,
    )


def _assert_silent(result: subprocess.CompletedProcess) -> None:
    assert (result.returncode, result.stdout) == (0, ""), result.stderr


def _sent_context(event: str, cwd: Path) -> str:
    result = _run_kernel_hook(event, ROOT, cwd)
    assert result.returncode == 0, result.stderr
    out = json.loads(result.stdout)
    assert out["hookSpecificOutput"]["hookEventName"] == event
    return out["hookSpecificOutput"]["additionalContext"]


@needs_jq
@pytest.mark.parametrize("event", KERNEL_EVENTS)
def test_kernel_hook_sends_the_four_sections(event, tmp_path):
    assert _sent_context(event, tmp_path).rstrip("\n") == kernel_text()


@needs_jq
def test_kernel_hook_sends_no_other_section(tmp_path):
    context = _sent_context("SessionStart", tmp_path)
    headings = [line for line in context.splitlines() if line.startswith("## ")]
    assert headings == KERNEL_HEADINGS


@needs_jq
def test_kernel_hook_output_fits_the_context_limit(tmp_path):
    assert len(_sent_context("SessionStart", tmp_path)) < 10_000


@needs_jq
@pytest.mark.parametrize("event", KERNEL_EVENTS)
def test_kernel_hook_is_silent_without_a_plugin_root(event, tmp_path):
    _assert_silent(_run_kernel_hook(event, None, tmp_path))


@needs_jq
@pytest.mark.parametrize("event", KERNEL_EVENTS)
def test_kernel_hook_is_silent_without_a_claude_md(event, tmp_path):
    _assert_silent(_run_kernel_hook(event, tmp_path, tmp_path))


@needs_jq
@pytest.mark.parametrize("event", ["PreToolUse", "PostToolUse", "UserPromptSubmit", "Stop"])
def test_kernel_hook_is_silent_for_another_event(event, tmp_path):
    _assert_silent(_run_kernel_hook(event, ROOT, tmp_path))


def test_kernel_hook_says_so_when_jq_is_missing(tmp_path):
    """Both hooks need jq. A silent exit would leave a repo with no house style and no audit."""
    env = {"PATH": str(tmp_path), "CLAUDE_PLUGIN_ROOT": str(ROOT)}
    command = [shutil.which("bash"), str(KERNEL_HOOK)]
    result = subprocess.run(command, input='{"hook_event_name": "SessionStart"}', text=True, capture_output=True, env=env)
    assert result.returncode == 0
    assert "jq" in json.loads(result.stdout)["systemMessage"]
