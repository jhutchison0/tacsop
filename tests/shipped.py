"""What the `sop` plugin ships, read from the marketplace file, for the tests that check it."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"


def plugin() -> dict:
    return json.loads(MARKETPLACE.read_text(encoding="utf-8"))["plugins"][0]


def shipped_skills() -> list[str]:
    return [Path(path).name for path in plugin()["skills"]]


def shipped_files() -> list[Path]:
    """Every text file a consumer receives: skill folders, commands, agents, and hook scripts."""
    entry = plugin()
    skills = [file for path in entry["skills"] for file in sorted((ROOT / path).rglob("*.md"))]
    listed = [ROOT / path for path in entry["commands"] + entry["agents"]]
    hooks = {ROOT / name for name in re.findall(r"\.claude/hooks/[\w.-]+", json.dumps(entry["hooks"]))}
    return skills + listed + sorted(hooks)
