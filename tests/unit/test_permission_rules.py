"""The hub's ask rules: which commands stop for the user, and which known ones do not.

CONOP ARMORY task 1c. The list is short on purpose. On 2026-12-22 the plan's fifteen
rules were counted over 29 past hub sessions on one machine: a mean of 18 prompts a
session, against a bar of 3. These four come to 0.21.

``prompts`` models Claude Code's matching: split a command on shell operators, then
match each part against a rule where ``*`` is any text. It is close, not identical.
"""

import json
import re
from pathlib import Path

import pytest

SETTINGS = Path(__file__).resolve().parents[2] / ".claude" / "settings.json"

ASK = [
    "Bash(git clean*)",
    "Bash(git -C * clean*)",
    "Bash(mc rm*)",
    "Bash(uv cache clean*)",
]


def permissions() -> dict:
    return json.loads(SETTINGS.read_text(encoding="utf-8"))["permissions"]


def prompts(command: str) -> bool:
    rules = [rule.removeprefix("Bash(").removesuffix(")") for rule in permissions().get("ask", [])]
    parts = [part.strip() for part in re.split(r"&&|\|\||[;|&\n()]", command)]
    return any(
        re.fullmatch(".*".join(map(re.escape, rule.split("*"))), part, re.S)
        for rule in rules
        for part in parts
    )


def test_the_ask_list_is_exactly_these_rules():
    assert permissions().get("ask") == ASK


@pytest.mark.parametrize(
    "command",
    [
        "git clean -fdx",
        "echo probe && git clean -n",
        "git -C sub clean -fd",
        "mc rm --recursive --force alias/bucket",
        "uv cache clean",
    ],
)
def test_an_irreversible_command_stops_for_the_user(command):
    assert prompts(command)


@pytest.mark.parametrize("command", ["git status", "uv cache dir", "mc ls alias/bucket", "git commit -m 'clean up'"])
def test_an_ordinary_command_does_not(command):
    assert not prompts(command)


@pytest.mark.parametrize(
    "command",
    [
        "rm -rf build",  # left out by count: most recursive deletes clean temp folders
        "git add -A",  # left out by count
        "git commit -am message",  # left out with git add -A: a commit can be undone
        "mc rb --force alias/bucket",
        "uv cache prune",
        "/usr/bin/git clean -fdx",
        "find . -delete",
    ],
)
def test_a_known_gap_still_runs_without_asking(command):
    """Not a wish: a record. A rule that closes one of these moves its line up."""
    assert not prompts(command)
