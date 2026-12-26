"""Move a repo from copies of this hub's workflow files to the `sop` plugin.

Usage: python scripts/migrate_to_plugin.py <repo> [--write]

Shows the plan and changes nothing unless --write is given. It never commits,
installs, or touches src/ or tests/. Exit 0 when the repo holds no copy that
shadows the plugin, 1 while one remains, 2 when it refuses.
"""

from __future__ import annotations

import argparse
import difflib
import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_repo
import propagate_doctrine

HUB = Path(__file__).resolve().parents[1]
SETTINGS = ".claude/settings.json"
AUDIT_HOOK = "post-tool-shift-left-audit.sh"
KERNEL = re.compile(r"## (Prose|Figure|Claim|Picture) Style\s*$")
AUDITS = ".claude/audits/"
# What propagate_doctrine.build_notification writes above the entries.
# Matched as whole lines: a note added to one must keep the file.
NOTICE_HEADER = re.compile(
    r"# Upstream Doctrine Update"
    r"|\*\*Source\*\*: \[(tacsop|utils)\]\([^)]*\) — shared workflow template"
    r"|\*\*Action\*\*: Review changes below and selectively merge"
    r" into your project's command files\."
    r"|\*\*Cleanup\*\*: Delete this file after reviewing\."
    r"|---"
)
DOCTRINE = "docs/doctrine-updates.md"
# Files that travelled beside the plugin's own and have no use without them.
COMPANIONS = (
    ".claude/skills/SKILLS_FRAMEWORK.md",
    "docs/session-doc-format.md",
    "docs/plans/CONOP-FORMAT.md",
    "docs/plans/OPORD-FORMAT.md",
    "docs/adr/ADR-FORMAT.md",
    ".claude/skills/shift-left-testing.md",
    ".claude/skills/session-end.md",
    ".claude/skills/configuration-management.md",
    ".claude/skills/python-venv-management.md",
)


def _git(repo: Path, *args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "core.quotePath=false", *args],
        input=stdin,
        check=True,
        capture_output=True,
    ).stdout


def _history() -> dict[str, dict[str, str]]:
    """Every content the hub ever held: path -> {blob: newest commit with it}."""
    log = _git(
        HUB,
        "log",
        "--all",
        "-m",
        "--raw",
        "--no-abbrev",
        "--no-renames",
        "--format=%x01%h",
        "--",
        ".claude",
        "docs",
        "CLAUDE.md",
    )
    held: dict[str, dict[str, str]] = {}
    commit = ""
    for line in log.decode().splitlines():
        if line.startswith("\x01"):
            commit = line[1:8]
        elif line.startswith(":"):
            meta, path = line.split("\t", 1)
            blob = meta.split()[3]
            if blob.strip("0"):
                held.setdefault(path, {}).setdefault(blob, commit)
    return held


def _blobs(ids: list[str]) -> dict[str, bytes]:
    """The contents of many hub blobs, in one git call."""
    out = _git(
        HUB, "cat-file", "--batch", stdin="".join(f"{i}\n" for i in ids).encode()
    )
    contents, at = {}, 0
    for blob in ids:
        end = out.index(b"\n", at)
        size = int(out[at:end].split()[2])
        contents[blob] = out[end + 1 : end + 1 + size].replace(b"\r\n", b"\n")
        at = end + 2 + size
    return contents


def _plugin_paths() -> tuple[list[str], list[str]]:
    """The skill folders and the single files the plugin ships, as it lists them."""
    text = (HUB / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    skills, files = [], []
    for plugin in json.loads(text)["plugins"]:
        skills += [path.removeprefix("./") for path in plugin.get("skills", [])]
        for kind in ("commands", "agents"):
            files += [path.removeprefix("./") for path in plugin.get(kind, [])]
        hooks = json.dumps(plugin.get("hooks", {}))
        files += re.findall(r'\$\{CLAUDE_PLUGIN_ROOT\}[\\"]*/([^\s"\\]+)', hooks)
    return skills, sorted(set(files))


def _copies(repo: Path, held: dict[str, dict[str, str]]) -> list[str]:
    """The repo's files that stand where the plugin's files would, or beside them."""
    skills, files = _plugin_paths()
    teams = [name for name in held if re.fullmatch(r"\.claude/teams/[^/]+\.md", name)]
    found = [
        name
        for name in [*files, *COMPANIONS, *sorted(teams)]
        if (repo / name).is_file()
    ]
    for folder in skills:
        found += [
            path.relative_to(repo).as_posix()
            for path in sorted((repo / folder).rglob("*"))
            if path.is_file()
        ]
    return found


def _changed_lines(mine: bytes, theirs: bytes) -> int:
    matcher = difflib.SequenceMatcher(
        None, theirs.splitlines(), mine.splitlines(), autojunk=False
    )
    return sum(
        max(i2 - i1, j2 - j1)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes()
        if tag != "equal"
    )


def _packages(repo: Path) -> list[bytes]:
    """Names that may stand in the repo where the hub says ``myproject``."""
    source = repo / "src"
    folders = source.iterdir() if source.is_dir() else []
    return [b"myproject"] + [path.name.encode() for path in folders if path.is_dir()]


def _shadows(repo: Path, name: str) -> bool:
    """Whether this remaining file still takes the plugin's place."""
    skills, files = _plugin_paths()
    for folder in skills:
        if name.startswith(folder + "/"):
            return (repo / folder / "SKILL.md").is_file()
    return name in files


def _plan_copies(
    repo: Path, held: dict[str, dict[str, str]]
) -> tuple[dict[str, bytes | None], list[str], list[str]]:
    """Which copies to delete (path -> None), what to print, which files stay."""
    copies = _copies(repo, held)
    contents = _blobs(sorted({blob for name in copies for blob in held.get(name, {})}))
    packages = _packages(repo)
    writes: dict[str, bytes | None] = {}
    lines, kept = [], []
    for name in copies:
        mine = (repo / name).read_bytes().replace(b"\r\n", b"\n")
        versions = held.get(name, {})
        if (repo / name).resolve() != repo / name:
            kept.append(name)
            lines.append(f"keep {name}: reached through a symlink")
            continue
        if any(
            contents[blob].replace(b"myproject", package) == mine
            for blob in versions
            for package in packages
        ):
            writes[name] = None
            lines.append(f"delete {name}")
            continue
        kept.append(name)
        if not versions:
            lines.append(f"keep {name}: not in the hub")
            continue
        count, commit = min(
            (_changed_lines(mine, contents[blob]), commit)
            for blob, commit in versions.items()
        )
        lines.append(f"keep {name}: {count} line(s) differ from hub {commit}")
    return writes, lines, kept


class Refusal(Exception):
    """A state the script will not touch."""


def _without_audit_hook(hooks: dict) -> list[str]:
    """Drop the audit script's PostToolUse entries, and whatever that empties.

    Returns the commands dropped.
    """
    entries, removed = [], []
    for entry in hooks.get("PostToolUse", []):
        kept = []
        for hook in entry["hooks"]:
            command = hook.get("command", "")
            if AUDIT_HOOK not in command:
                kept.append(hook)
                continue
            if re.search(r"[;&|]", command):
                raise Refusal(f"a hook chains the audit with more: {command}")
            removed.append(command)
        if len(kept) == len(entry["hooks"]):
            entries.append(entry)
        elif kept:
            entries.append({**entry, "hooks": kept})
    if entries:
        hooks["PostToolUse"] = entries
    else:
        hooks.pop("PostToolUse", None)
    return removed


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """A JSON object; a repeated key would lose its first value on rewrite."""
    found = dict(pairs)
    if len(found) != len(pairs):
        keys = [key for key, _ in pairs]
        repeated = next(key for key in keys if keys.count(key) > 1)
        raise ValueError(f"repeated key {repeated!r}")
    return found


def _new_settings(repo: Path, hook_gone: bool) -> tuple[bytes | None, list[str]]:
    """The settings file with the plugin on, and what to print.

    The file is None if it needs no change.
    """
    removed: list[str] = []
    path = repo / SETTINGS
    text = path.read_bytes().decode("utf-8-sig") if path.is_file() else "{}"
    wanted = json.loads(new_repo._settings())  # what a seeded repo gets
    try:
        settings, before = (
            json.loads(text, object_pairs_hook=_unique_keys) for _ in range(2)
        )
        settings.setdefault("enabledPlugins", {}).update(wanted["enabledPlugins"])
        sources = settings.get("extraKnownMarketplaces") or {}
        if sources.pop(new_repo.MARKETPLACE, None) and not sources:
            del settings["extraKnownMarketplaces"]
        permissions = settings.setdefault("permissions", {})
        allow = permissions.setdefault("allow", [])
        if "Read" not in allow:
            allow += [r for r in wanted["permissions"]["allow"] if r not in allow]
        if hook_gone and "hooks" in settings:
            removed = _without_audit_hook(settings["hooks"])
            if not settings["hooks"]:
                del settings["hooks"]
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        raise Refusal(f"{SETTINGS} does not parse as settings: {error}") from error
    if path.is_file() and settings == before:
        return None, []
    out = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
    out = out.replace("\n", "\r\n" if "\r\n" in text else "\n")
    notes = [f"write {SETTINGS}: sop plugin on"]
    notes += [f"{SETTINGS}: remove hook {command}" for command in removed]
    return out.encode(), notes


def _sections(text: str) -> list[tuple[int, int, str]]:
    """Each kernel section as (first line, line after its last text, its text)."""
    lines = text.splitlines()
    fenced = [inside for _, inside in propagate_doctrine._with_fences(text)]
    ends = [
        n for n, line in enumerate(lines) if not fenced[n] and re.match("##? ", line)
    ] + [len(lines)]
    found = []
    for start, end in itertools.pairwise(ends):
        if KERNEL.match(lines[start]):
            while not lines[end - 1].strip() or lines[end - 1].strip() == "---":
                end -= 1
            found.append((start, end, "\n".join(lines[start:end])))
    return found


def _new_claude_md(
    repo: Path, held: dict[str, dict[str, str]]
) -> tuple[bytes | None, list[str]]:
    """CLAUDE.md without the kernels the plugin now sends, and what to print."""
    path = repo / "CLAUDE.md"
    if not path.is_file():
        return None, []
    raw = path.read_bytes().decode()
    hub_texts = set()
    for data in _blobs(sorted(held.get("CLAUDE.md", {}))).values():
        try:
            hub_texts |= {section for _, _, section in _sections(data.decode())}
        except ValueError:  # an old version with a fence left open
            continue
    packages = _packages(repo)
    hub_texts = {
        t.replace("myproject", package.decode())
        for t in hub_texts
        for package in packages
    }
    lines = raw.splitlines(keepends=True)
    notes, cut = [], []
    try:
        sections = _sections(raw)
    except ValueError as error:
        return None, [f"keep CLAUDE.md: {error}"]
    for start, end, section in sections:
        heading = lines[start].strip()
        if section not in hub_texts:
            notes.append(f"keep CLAUDE.md section {heading}: edited")
            continue
        while end < len(lines) and not lines[end].strip():
            end += 1
        cut.append((start, end))
        notes.append(f"CLAUDE.md: delete section {heading}")
    for start, end in reversed(cut):
        del lines[start:end]
    return ("".join(lines).encode() if cut else None), notes


def _new_gitignore(repo: Path) -> bytes | None:
    path = repo / ".gitignore"
    text = path.read_bytes().decode() if path.is_file() else ""
    if any(line.strip().strip("/") == AUDITS.strip("/") for line in text.splitlines()):
        return None
    eol = "\r\n" if "\r\n" in text else "\n"
    if text and not text.endswith("\n"):
        text += eol
    return f"{text}{AUDITS}{eol}".encode()


def _memory_copies(repo: Path) -> tuple[dict[str, bytes], list[str]]:
    """Each shipped agent's memory under the name the plugin agent reads."""
    writes, lines = {}, []
    for name in _plugin_paths()[1]:
        if not name.startswith(".claude/agents/"):
            continue
        agent = Path(name).stem
        old, new = (
            Path(".claude/agent-memory") / agent,
            Path(".claude/agent-memory") / f"sop-{agent}",
        )
        files = [path for path in (repo / old).rglob("*") if path.is_file()]
        if not files:
            continue
        if any(path.is_file() for path in (repo / new).rglob("*")):
            unread = [
                inner.as_posix()
                for inner in sorted(path.relative_to(repo / old) for path in files)
                if not (repo / new / inner).is_file()
                or (repo / new / inner).read_bytes()
                != (repo / old / inner).read_bytes()
            ]
            if unread:
                lines.append(
                    f"keep {old.as_posix()}/: {len(unread)} file(s) not in"
                    f" {new.name}/: {', '.join(unread)}"
                )
            continue
        for path in files:
            target = new / path.relative_to(repo / old)
            writes[target.as_posix()] = path.read_bytes()
        lines.append(f"copy {old.as_posix()}/ to {new.as_posix()}/")
    return writes, lines


def _entries(text: str) -> tuple[list[str], list[str]]:
    """The lines above the first dated entry, and each entry without its rule."""
    above: list[str] = []
    entries: list[list[str]] = []
    for line, fenced in propagate_doctrine._with_fences(text):
        if not fenced and propagate_doctrine.ENTRY_HEADING.match(line):
            entries.append([])
        (entries[-1] if entries else above).append(line.rstrip())
    return above, [re.sub(r"(\n+---)?\n*$", "", "\n".join(e)) for e in entries]


def _plan_notices(
    repo: Path, held: dict[str, dict[str, str]]
) -> tuple[dict[str, None], list[str]]:
    """Whether the doctrine notice and its delivery mark hold only hub text."""
    notice = repo / propagate_doctrine.NOTIFICATION_FILENAME
    mark = repo / propagate_doctrine.MARK_FILENAME
    if not (notice.is_file() or mark.is_file()):
        return {}, []
    sent, headings = set(), set()
    for data in _blobs(sorted(held.get(DOCTRINE, {}))).values():
        for part in re.split(r"\n---\n", data.decode(), maxsplit=1)[1:]:
            try:
                sent |= set(_entries(part)[1])
            except ValueError:  # an old version with a fence left open
                continue
    headings = {entry.splitlines()[0] for entry in sent}
    writes, lines = {}, []
    if notice.is_file():
        name = propagate_doctrine.NOTIFICATION_FILENAME
        text = notice.read_bytes().decode()  # outside: not UTF-8 is a refusal
        try:
            above, entries = _entries(text)
            strange = [
                line for line in above if line and not NOTICE_HEADER.fullmatch(line)
            ]
            strange += [e.splitlines()[0] for e in entries if e not in sent]
        except ValueError as error:
            strange = [str(error)]
        if strange:
            lines += [f"keep {name}: not hub text: {line}" for line in strange]
        else:
            writes[name] = None
            lines.append(f"delete {name}")
    if mark.is_file():
        name = propagate_doctrine.MARK_FILENAME
        marked = [x.rstrip() for x in mark.read_bytes().decode().splitlines() if x]
        if marked and set(marked) <= headings:
            writes[name] = None
            lines.append(f"delete {name}")
        else:
            lines.append(f"keep {name}: a line is not a hub heading")
    return writes, lines


def _common_dir(path: Path) -> Path:
    """The git folder a checkout shares with its worktrees."""
    out = _git(path, "rev-parse", "--git-common-dir").decode().strip()
    return (path / out).resolve()


def _check_repo(repo: Path) -> None:
    """Refuse a place this script must not change."""
    try:
        top = _git(repo, "rev-parse", "--show-toplevel").decode().strip()
    except (subprocess.CalledProcessError, OSError) as error:
        raise Refusal(f"{repo} is not a git repo") from error
    if Path(top).resolve() != repo:
        raise Refusal(f"{repo} is not a git repo; it sits inside {top}")
    try:
        _git(repo, "rev-parse", "--verify", "-q", "HEAD")
    except subprocess.CalledProcessError as error:
        raise Refusal(f"{repo} has no commit yet") from error
    manifest = repo / ".claude-plugin" / "marketplace.json"
    ships = manifest.is_file() and re.search(
        rf'"name":\s*"{new_repo.MARKETPLACE}"', manifest.read_text(encoding="utf-8")
    )
    common = _common_dir(repo)
    if ships or common == _common_dir(HUB):
        raise Refusal(f"{repo} is the hub or a copy of it")
    try:
        excluded = propagate_doctrine.excluded_repos()
    except ValueError as error:
        raise Refusal(str(error)) from error
    projects = propagate_doctrine.PROJECTS_DIR.resolve()
    for checkout in (repo, common.parent):  # a worktree answers for its checkout
        if checkout.is_relative_to(projects):
            rel = checkout.relative_to(projects).as_posix()
            if propagate_doctrine._is_excluded(rel, excluded):
                raise Refusal(f"{rel} is under propagation.exclude")


def _check_clean(repo: Path, writes: dict[str, bytes | None]) -> None:
    """Refuse a write through a symlink, or over uncommitted tracked changes."""
    for name in writes:
        if (repo / name).resolve() != repo / name:
            raise Refusal(f"{name} is reached through a symlink")
    paths = [n for n in writes if n != propagate_doctrine.MARK_FILENAME]
    if not paths:
        return
    status = _git(
        repo,
        "--literal-pathspecs",
        "status",
        "--porcelain",
        "-z",
        "--untracked-files=no",
        "--",
        *paths,
    )
    changed = [entry[3:] for entry in status.decode().split("\0") if entry]
    if changed:
        raise Refusal(f"uncommitted changes: {', '.join(changed)}")


def _apply(repo: Path, writes: dict[str, bytes | None]) -> None:
    for name, data in writes.items():
        path = repo / name
        if data is None:
            path.unlink()
            for folder in path.parents:
                if folder == repo or any(folder.iterdir()):
                    break
                folder.rmdir()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


def main(argv: list[str] | None = None) -> int:
    """Plan, and with --write apply, one repo's move to the plugin.

    Args:
        argv: Command-line arguments, without the program name.

    Returns:
        The exit status described in the module docstring.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument("--write", action="store_true", help="default: show only")
    args = parser.parse_args(argv)
    repo = args.repo.resolve()

    try:
        _check_repo(repo)
        held = _history()
        writes, lines, kept = _plan_copies(repo, held)
        hook = f".claude/hooks/{AUDIT_HOOK}"
        hook_gone = not (repo / hook).is_file() or writes.get(hook, b"") is None
        settings, notes = _new_settings(repo, hook_gone)
        lines += notes
        if settings is not None:
            writes[SETTINGS] = settings
        claude_md, notes = _new_claude_md(repo, held)
        lines += notes
        if claude_md is not None:
            writes["CLAUDE.md"] = claude_md
        ignore = _new_gitignore(repo)
        if ignore is not None:
            writes[".gitignore"] = ignore
            lines.append(f".gitignore: add {AUDITS}")
        memory, notes = _memory_copies(repo)
        writes |= memory
        lines += notes
        notices, notes = _plan_notices(repo, held)
        writes |= notices
        lines += notes
        _check_clean(repo, writes)
    except (Refusal, UnicodeDecodeError) as refusal:
        print(f"refused, nothing written: {refusal}", file=sys.stderr)
        return 2
    if not writes:
        lines.append("nothing to do")
    elif not args.write:
        lines.append("dry run; --write applies this")
    print(*lines, sep="\n")
    if args.write:
        _apply(repo, writes)
    # A dry run leaves every copy in place, the ones it would delete included.
    remaining = kept + (
        [] if args.write else [n for n, d in writes.items() if d is None]
    )
    return 1 if any(_shadows(repo, name) for name in remaining) else 0


if __name__ == "__main__":
    sys.exit(main())
