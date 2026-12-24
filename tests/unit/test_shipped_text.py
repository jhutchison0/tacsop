"""The text the `sop` plugin ships stays true in a repo that holds no copy of the hub.

In a plugin install the files sit in the plugin cache. A hub path names nothing
there, and a link out of a skill folder opens the hub's copy of a project file.
So shipped text names skills, not paths, and names only skills that ship.
"""

import re
from pathlib import Path

import pytest
import yaml

from tests.shipped import ROOT, plugin, shipped_files, shipped_skills
from tests.unit.test_plugin_marketplace import kernel_text

BANNED = [
    ".claude/skills/",
    ".claude/commands/",
    ".claude/agents/",
    ".claude/hooks/",
    ".claude/README.md",
    "myproject",
    "decision_science/",
]

# (file, exact substring) -> why the banned path inside it is right in a consumer too.
ALLOWED = {
    (".claude/commands/pcc.md", "LANGUAGE.md .claude/README.md "):
        "check 5 scans the consumer's own roster, and skips it when absent",
    (".claude/commands/pcc.md", "`.claude/agents/` never matches"):
        "the example of a directory reference that check 5 cannot see",
    (
        ".claude/skills/maintaining-ubiquitous-language/SKILL.md",
        "defined in `.claude/skills/<name>/SKILL.md` (directory form, preferred) "
        "or `.claude/skills/<name>.md`",
    ): "the glossary defines where a skill lives",
    (".claude/skills/traversing-the-knowledge-base/SKILL.md", "LANGUAGE.md, `.claude/README.md`"):
        "the list of surfaces that check 5 scans",
}

HUB_SKILLS = sorted(p.name for p in (ROOT / ".claude" / "skills").iterdir() if p.is_dir())
UNSHIPPED = sorted(set(HUB_SKILLS) - set(shipped_skills()))
AGENTS = [ROOT / path for path in plugin()["agents"]]


def _name(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _lines(path: Path) -> list[tuple[int, str]]:
    assert path.is_file(), f"{_name(path)} is listed in the plugin and does not exist"
    return list(enumerate(path.read_text(encoding="utf-8").splitlines(), 1))


def _named(skills: list[str], text: str) -> list[str]:
    return [s for s in skills if re.search(rf"(?<![\w-]){re.escape(s)}(?![\w-])", text)]


def _report(problem: str, found: list[str]) -> str:
    return "\n".join([f"{len(found)} line(s) {problem}:", *found])


shipped = pytest.mark.parametrize(
    "path", shipped_files(), ids=[_name(p).removeprefix(".claude/") for p in shipped_files()]
)


@shipped
def test_shipped_file_names_no_hub_path(path):
    found = []
    for number, line in _lines(path):
        rest = line
        for file, allowed in ALLOWED:
            if file == _name(path):
                rest = rest.replace(allowed, "")
        hits = [banned for banned in BANNED if banned in rest]
        if hits:
            found.append(f"{_name(path)}:{number}: {', '.join(hits)}")
    assert not found, _report("name a path only the hub has", found)


@pytest.mark.parametrize("file,substring", ALLOWED, ids=[Path(f).parent.name for f, _ in ALLOWED])
def test_allowlist_entry_is_still_used(file, substring):
    path = ROOT / file
    assert path in shipped_files(), f"{file} no longer ships"
    assert substring in path.read_text(encoding="utf-8"), f"{file} no longer says: {substring}"
    assert any(banned in substring for banned in BANNED), "this entry excuses nothing"


@shipped
def test_shipped_file_has_no_link_climbing_out_of_its_folder(path):
    found = [f"{_name(path)}:{n}" for n, line in _lines(path) if "](../" in line]
    assert not found, _report("link to the hub's copy of a project file", found)


@shipped
def test_shipped_file_names_only_shipped_skills(path):
    found = [
        f"{_name(path)}:{number}: {', '.join(_named(UNSHIPPED, line))}"
        for number, line in _lines(path)
        if "hub draft" not in line and _named(UNSHIPPED, line)
    ]
    assert not found, _report("name a skill the plugin does not ship", found)


@pytest.mark.parametrize("agent", AGENTS, ids=[p.stem for p in AGENTS])
def test_agent_may_open_a_skill(agent):
    """The kernel hook tells every agent to follow skills; a `tools:` list without `Skill` stops it from loading one."""
    tools = yaml.safe_load(agent.read_text(encoding="utf-8").split("\n---\n", 1)[0][4:])["tools"]
    assert "Skill" in [t.strip() for t in tools.split(",")], f"{_name(agent)}'s tools line lacks Skill"


def test_kernels_name_only_shipped_skills():
    assert _named(HUB_SKILLS, kernel_text()), "the kernels name no skill, so this checks nothing"
    assert not _named(UNSHIPPED, kernel_text())


RUNS = [ROOT / path for path in plugin()["commands"] + plugin()["agents"]]


@pytest.mark.parametrize("path", RUNS, ids=[p.stem for p in RUNS])
def test_a_shipped_step_runs_the_repos_own_pytest(path):
    """A bare `pytest` is whichever environment the shell carries, so /pcc could pass on another repo's."""
    bare = re.compile(r"(?:^|`)pytest(?: -|`$|$| +#)|Run `pytest|the full `pytest`")
    found = [f"{path.stem}:{n}: {line}" for n, line in _lines(path) if bare.search(line)]
    assert not found, _report("run a bare pytest", found)


RULE = "the test command this repo's `CLAUDE.md` names. Only if it names none"


@pytest.mark.parametrize("name", ["commands/session-start", "commands/pcc", "commands/sitrep", "agents/test-runner", "agents/python-prototyper"])
def test_a_shipped_step_asks_the_repo_which_tests_are_safe(name):
    """One consumer's bare suite selects tests that drive hardware."""
    assert RULE in (ROOT / ".claude" / f"{name}.md").read_text(encoding="utf-8")


def test_a_project_note_may_not_switch_off_a_push_blocking_check():
    assert "It may not drop check 1, 2 or 7." in (ROOT / ".claude/commands/pcc.md").read_text(encoding="utf-8")


def test_no_shipped_text_tells_a_repo_to_edit_the_hook():
    text = "".join((ROOT / f".claude/skills/shift-left-testing/{name}.md").read_text() for name in ("SCRIPTS", "ENFORCEMENT"))
    assert ".claude/project/audit-paths" in text
    assert "to the pattern that decides scope" not in text


def test_session_end_sends_a_shared_lesson_up():
    """Doctrine flows down in the plugin; a lesson flows up in this file, which the hub collects."""
    text = (ROOT / ".claude/commands/session-end.md").read_text(encoding="utf-8")
    step = text.split("## Step 5.5: ", 1)[1].split("\n## ", 1)[0]
    assert "`.claude/upstream-lesson.md`" in step and "never a private name" in step
