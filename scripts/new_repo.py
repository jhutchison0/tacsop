"""Write a new repo that takes its workflow from the `sop` plugin."""

import argparse
import json
import keyword
import re
import shlex
import sys
from datetime import date
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
SEED = HUB / "scripts" / "seed"  # the new repo's own short files, by their path there
TEMPLATE_NAME = "myproject"
MARKETPLACE, PLUGIN, REPO = "tacsop", "sop", "jhutchison0/tacsop"

# Hub files that travel; "myproject" in a path or a file becomes the new package.
COPIED = (
    "LICENSE",
    ".gitignore",
    ".gitattributes",
    "docs/session-doc-format.md",
    "docs/adr/ADR-FORMAT.md",
    "docs/plans/CONOP-FORMAT.md",
    "docs/plans/OPORD-FORMAT.md",
    "src/myproject/__init__.py",
    "src/myproject/utils/__init__.py",
    "src/myproject/utils/logger.py",
    "src/myproject/utils/machine.py",
    "src/myproject/utils/gaps.py",
    "tests/__init__.py",
    "tests/conftest.py",
    "tests/isolation.py",
    "tests/unit/__init__.py",
    "tests/unit/test_isolation.py",
    "tests/unit/test_logger.py",
    "tests/unit/test_machine.py",
    "tests/unit/test_gaps.py",
    "tests/unit/test_package_layout.py",
)


# Files the new repo gets from scripts/seed/. Listed, so a stray file there cannot travel.
SEEDED = (
    ".env.example",
    "CLAUDE.md",
    "CONTEXT.md",
    "LANGUAGE.md",
    "README.md",
    "config/project.yaml",
    "docs/design/pillars.md",
    "docs/design/roadmap.md",
    "docs/gaps.md",
    "docs/tasks.md",
    "pyproject.toml",
)

# Folders of the new repo and packages its suite imports: a package of that name would hide them.
TAKEN = ("tests", "src", "yaml", "dotenv", "pytest", "hypothesis", "setuptools")


def _settings() -> bytes:
    """Project settings: the plugin, a read of its cache, and whatever the hub asks before running.

    A skill's sidecar files sit in the plugin cache, outside the project. Manual mode asks before reading them,
    and a `-p` run in its default mode is refused. The rule names the default config folder, so it misses when
    CLAUDE_CONFIG_DIR moves it.
    """
    hub = json.loads((HUB / ".claude" / "settings.json").read_text(encoding="utf-8"))
    settings = {
        "extraKnownMarketplaces": {MARKETPLACE: {"source": {"source": "github", "repo": REPO}}},
        "enabledPlugins": {f"{PLUGIN}@{MARKETPLACE}": True},
        "permissions": {
            "allow": [f"Read(~/.claude/plugins/cache/{MARKETPLACE}/{PLUGIN}/**)"],
            "ask": hub.get("permissions", {}).get("ask", []),
        },
    }
    return (json.dumps(settings, indent=2) + "\n").encode()


def _banned_words() -> bytes:
    """The hub glossary's "Cruft Words" section, which the Prose Style kernel points at."""
    glossary = (HUB / "LANGUAGE.md").read_text(encoding="utf-8")
    section = glossary[glossary.index("## Cruft Words") :].split("\n---")[0].rstrip()
    return f"\n{section}\n".encode()


def _contents(package: str) -> dict[str, bytes]:
    """Every file of the new repo, by its path there."""
    old, new = TEMPLATE_NAME.encode(), package.encode()
    sources = {path: HUB / path for path in COPIED}
    sources |= {path: SEED / path for path in SEEDED}
    files = {
        path.replace(TEMPLATE_NAME, package): source.read_bytes().replace(old, new)
        for path, source in sources.items()
    }
    files["LANGUAGE.md"] += _banned_words()
    files["docs/gaps.md"] = files["docs/gaps.md"].replace(b"__TODAY__", date.today().isoformat().encode())
    files[".claude/settings.json"] = _settings()
    files["docs/sessions/.gitkeep"] = files["docs/reviews/.gitkeep"] = b""
    return files


def _package_name(destination: Path) -> str:
    """The package named by the destination's folder; ValueError if it cannot be one."""
    name = destination.name.replace("-", "_")
    # Stricter than an identifier: pip refuses a project name that starts or ends with "_".
    if not re.fullmatch(r"[A-Za-z](?:[A-Za-z0-9_]*[A-Za-z0-9])?", name) or keyword.iskeyword(name):
        raise ValueError(f"'{name}' is not a usable package name; rename the folder")
    if name in sys.stdlib_module_names or name in TAKEN:
        raise ValueError(f"a package named '{name}' would shadow another '{name}'; rename the folder")
    return name


def seed(destination: Path) -> None:
    """Write a new repo at `destination`, named after that folder.

    Args:
        destination: A path that does not exist yet, or an empty folder.

    Raises:
        ValueError: The destination is occupied or inside this repo, or its name cannot be a package.
    """
    destination = destination.resolve()
    if destination.is_relative_to(HUB):
        raise ValueError(f"{destination} is inside {HUB}; choose a folder outside it")
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError(f"{destination} exists and is not an empty folder")
    # Read everything before the first write, so a missing hub file writes nothing.
    for name, data in _contents(_package_name(destination)).items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def _next_steps(destination: Path) -> str:
    return f"""Wrote {destination}. Next:

  cd {shlex.quote(str(destination))}
  git init -b main
  git add .
  git commit -m "[infra] Start from the tacsop seed"
  uv venv --managed-python --python 3.12
  uv pip install --python .venv -e ".[dev]"
  .venv/bin/pytest

Install the plugin, once in each clone. The repo has no commands, agents, or house style until you do.
Its hooks need jq.

  claude plugin marketplace add {REPO} --scope project
  claude plugin install {PLUGIN}@{MARKETPLACE} --scope project

Then run `claude` here once and choose "Yes, I trust this folder". Until you do,
Claude ignores this repo's read permission, and a `claude -p` run in its default
mode cannot open a skill's extra files.

To update the plugin later:

  claude plugin marketplace update {MARKETPLACE}
  claude plugin update {PLUGIN}@{MARKETPLACE} --scope project"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("destination", type=Path, nargs="?", help="the new repo's folder; its name names the package")
    what.add_argument("--list", action="store_true", help="print the seeded files, which no plugin update touches")
    arguments = parser.parse_args()
    if arguments.list:
        print(*sorted(_contents("<package>")), sep="\n")
        return
    destination = arguments.destination.resolve()
    try:
        seed(destination)
    except ValueError as error:
        sys.exit(f"new_repo: {error}")
    except OSError as error:
        sys.exit(f"new_repo: {error}\nIf a partial copy was written, delete {destination} before you run this again.")
    print(_next_steps(destination))


if __name__ == "__main__":
    main()
