"""Split a repo's docs/tasks.md into active, parked, and completed files.

Usage: python scripts/split_tasks.py <repo> [--write]

Text moves word for word. Nothing is written unless every non-blank line of
the old file is accounted for in the new ones.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

HEADERS = {
    "parked": (
        "# Parked Tasks",
        (
            "Open P3 items, moved out of `docs/tasks.md` so that a session does not"
            " read them until one is picked up."
        ),
    ),
    "completed": (
        "# Completed Tasks",
        "Finished items, moved out of `docs/tasks.md`.",
    ),
}
DONE = re.compile(r"- \[[xX]\]")
COMPLETED_HEADING = re.compile(r"## Completed\b")
# A backtick fence's info string holds no backtick; "```x``` text" is prose.
FENCE = re.compile(r"\s*(`{3,}(?=[^`]*$)|~{3,})")
RULE = re.compile(r"(-{3,}|\*{3,}|_{3,})\s*$")
BULLET = re.compile(r"[-*+] ")
OPEN = re.compile(r"\s*[-*+] \[ \]")
PARKED = re.compile(r"- \[ \] +(\*\*)?(\[P3\]|P3:)")


class Split(NamedTuple):
    """The three texts, plus what the script did to build them."""

    tasks: str
    parked: str
    completed: str
    n_parked: int
    n_completed: int
    dropped: list[str]
    added: list[str]  # boilerplate lines the split wrote itself


def split_tasks(text: str) -> Split:
    """Split the text of a tasks file.

    Args:
        text: Contents of docs/tasks.md.

    Returns:
        The new tasks.md, and the blocks to add to the parked and completed
        files (without their file headers).
    """
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += eol
    kept: list[str] = []
    # Each target maps a group heading to the lines moved under it.
    done: dict[str, list[str]] = {}
    parked: dict[str, list[str]] = {}
    n_done = n_parked = 0
    h2 = h3 = ""
    h3_at = 0  # where the current ### heading sits in kept
    lost: set[int] = set()  # the ### headings that gave up an item
    opaque = _opaque(lines)
    i = 0
    while i < len(lines):
        line = lines[i]
        if i in opaque:
            kept.append(line)
            i += 1
            continue
        if COMPLETED_HEADING.match(line):
            end = _section_end(lines, i, opaque)
            stop = _without_trailing_blanks(lines, end)
            # A rule that closes the section separates it from the next one.
            while RULE.match(lines[stop - 1]) and not lines[stop - 2].strip():
                stop = _without_trailing_blanks(lines, stop - 1)
            block = lines[i:stop]
            tail = lines[stop:end]
            pointers = [moved for moved in block[1:] if _is_pointer(moved, "completed")]
            rest = [moved for moved in block[1:] if moved not in pointers]
            if not any(moved.strip() for moved in rest):
                kept += lines[i:end]
                i = end
                continue
            if not pointers:
                if "" in done:
                    done[""].append(eol)
                done.setdefault("", []).extend(block)
                if any(moved.strip() for moved in tail):
                    kept += [moved for moved in tail if moved.strip()] + [eol]
            else:
                # An already split file: the heading and its sentence stay.
                kept += [line, eol, *pointers, *tail]
                while not rest[0].strip():
                    del rest[0]
                heading = f"## From Completed{eol}{eol}"
                done.setdefault(heading, []).extend(rest)
            n_done += sum(
                bool(BULLET.match(lines[at]))
                for at in range(i, i + len(block))
                if at not in opaque
            )
            i = end
            continue
        if line.startswith("## "):
            h2, h3 = line[3:].strip(), ""
        elif line.startswith("### "):
            h3, h3_at = line[4:].strip(), len(kept)
        is_done, is_parked = bool(DONE.match(line)), bool(PARKED.match(line))
        if not (is_done or is_parked):
            kept.append(line)
            i += 1
            continue
        end = _item_end(lines, i, opaque)
        last = _without_trailing_blanks(lines, end)
        origin = " / ".join(part for part in (h2, h3) if part)
        heading = f"## From {origin or 'the top of tasks.md'}{eol}{eol}"
        (done if is_done else parked).setdefault(heading, []).extend(lines[i:last])
        n_done += is_done
        n_parked += is_parked
        if h3:
            lost.add(h3_at)
        if kept and kept[-1].strip():
            kept += lines[last:end]
        i = end
    dropped = _drop_emptied(kept, lost)
    added = [
        heading.splitlines(keepends=True)[0] for heading in (*parked, *done) if heading
    ]
    for moved, name, noun in (
        (parked, "Parked", "Open P3 items"),
        (done, "Completed", "Completed items"),
    ):
        if moved:
            added += _add_pointer(kept, name, noun, eol)
    return Split(
        "".join(kept),
        _join(parked, eol),
        _join(done, eol),
        n_parked,
        n_done,
        dropped,
        added,
    )


def _is_pointer(line: str, target: str) -> bool:
    return f"tasks-{target}.md" in line and not line.startswith((" ", "\t", "-"))


def _add_pointer(kept: list[str], name: str, noun: str, eol: str) -> list[str]:
    """Make sure a ``## name`` section of ``kept`` names its target file.

    Returns the non-blank lines it wrote.
    """
    target = name.lower()
    pointer = f"{noun} are in `docs/tasks-{target}.md`.{eol}"
    opaque = _opaque(kept)
    for start, line in enumerate(kept):
        if start not in opaque and line.startswith(f"## {name}"):
            section = kept[start : _section_end(kept, start, opaque)]
            if not any(_is_pointer(present, target) for present in section):
                kept[start + 1 : start + 1] = [eol, pointer]
                return [pointer]
            return []
    _end_with_blank(kept, eol)
    kept += [f"## {name}{eol}", eol, pointer]
    return [f"## {name}{eol}", pointer]


def _end_with_blank(lines: list[str], eol: str) -> None:
    if lines and lines[-1].strip():
        lines.append(eol)


def _drop_emptied(kept: list[str], lost: set[int]) -> list[str]:
    """Remove from ``kept`` each ``###`` heading that has only blanks left."""
    dropped = []
    for start in sorted(lost, reverse=True):
        end = start + 1
        while end < len(kept) and not kept[end].startswith(("# ", "## ", "### ")):
            end += 1
        body = kept[start + 1 : end]
        if all(not line.strip() or RULE.match(line) for line in body):
            dropped.insert(0, kept[start])
            rules = [at for at, line in enumerate(body) if RULE.match(line)]
            del kept[start : start + 1 + rules[0] if rules else end]
    return dropped


def _join(groups: dict[str, list[str]], eol: str) -> str:
    return eol.join(heading + "".join(moved) for heading, moved in groups.items())


def _without_trailing_blanks(lines: list[str], end: int) -> int:
    while not lines[end - 1].strip():
        end -= 1
    return end


def _opaque(lines: list[str]) -> set[int]:
    """Indices of the lines after each fence or comment opener, through its closer.

    One that never closes is taken as text, so that one stray marker cannot
    carry the rest of the file into an item.
    """
    inside: set[int] = set()
    at = 0
    while at < len(lines):
        closer = _closer(lines[at])
        if closer:
            for end in range(at + 1, len(lines)):
                if closer.search(lines[end]):
                    inside.update(range(at + 1, end + 1))
                    at = end
                    break
        at += 1
    return inside


def _closer(line: str) -> re.Pattern[str] | None:
    """What would close the fence or HTML comment that ``line`` opens, if any."""
    fence = FENCE.match(line)
    if fence:
        marker = fence[1]
        return re.compile(rf"^\s*{marker[0]}{{{len(marker)},}}\s*$")
    prose = re.sub(r"`[^`]*`", "", line)
    if prose.rfind("<!--") > prose.rfind("-->"):
        return re.compile("-->")
    return None


def _section_end(lines: list[str], start: int, opaque: set[int]) -> int:
    """Index of the next ``#`` or ``##`` heading after ``start``."""
    end = start + 1
    while end < len(lines) and (
        end in opaque or not lines[end].startswith(("# ", "## "))
    ):
        end += 1
    return end


def _item_end(lines: list[str], start: int, opaque: set[int]) -> int:
    """Index after the item at ``start``: indented and blank lines belong to it."""
    end = start + 1
    while end < len(lines) and (
        end in opaque or lines[end][0] in " \t" or not lines[end].strip()
    ):
        end += 1
    return end


def _content(text: str) -> list[str]:
    """The non-blank lines, endings kept; a last line without one gets one."""
    eol = "\r\n" if "\r\n" in text else "\n"
    if text and not text.endswith(("\n", "\r")):
        text += eol
    return [line for line in text.splitlines(keepends=True) if line.strip()]


def _first_difference(old: str, split: Split) -> str | None:
    """The first line lost, changed, or invented by the split, if any."""
    before = _content(old)
    after = [
        line
        for part in (split.tasks, split.parked, split.completed)
        for line in _content(part)
    ]
    expected = Counter(before) + Counter(split.added)
    found = Counter(after) + Counter(split.dropped)
    for line in before + split.added + after:
        if expected[line] != found[line]:
            return line
    return None


def _open_items(text: str) -> list[str]:
    """The unfinished checkbox lines of ``text``, outside fences and comments."""
    lines = text.splitlines()
    opaque = _opaque(lines)
    return [
        line.strip()
        for at, line in enumerate(lines)
        if at not in opaque and OPEN.match(line)
    ]


def main(argv: list[str] | None = None) -> int:
    """Split ``<repo>/docs/tasks.md`` in place.

    Args:
        argv: Command-line arguments, without the program name.

    Returns:
        The exit status: 1 if the no-loss check fails, 2 if a file is not UTF-8.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument("--write", action="store_true", help="default: show only")
    args = parser.parse_args(argv)
    docs = args.repo / "docs"
    source = docs / "tasks.md"

    if not source.is_file():
        print(f"{args.repo}: no docs/tasks.md, nothing to split")
        return 0

    # Every file is read before the first write.
    paths = {name: docs / f"tasks-{name}.md" for name in HEADERS}
    try:
        old = _read(source)
        held = {n: _read(p) if p.exists() else "" for n, p in paths.items()}
    except UnicodeDecodeError as error:
        print(f"refused, nothing written: {error}", file=sys.stderr)
        return 2
    split = split_tasks(old)
    difference = _first_difference(old, split)
    if difference is not None:
        print(f"nothing written; this line differs: {difference!r}", file=sys.stderr)
        return 1
    moving = bool(split.parked or split.completed)
    eol = "\r\n" if "\r\n" in old else "\n"
    writes: list[tuple[Path, str, str]] = []  # path, before, after
    for name, block in (("parked", split.parked), ("completed", split.completed)):
        path, before = paths[name], held[name]
        after = before
        if block:
            head = before or eol.join([HEADERS[name][0], "", HEADERS[name][1], ""])
            if not head.endswith("\n"):
                head += eol
            after = head + eol + block
            if not args.write:
                print(f"would move to docs/{path.name}:\n{block}")
        writes.append((path, before, after))
    for item in _open_items(split.completed):
        print(f"open item moved: {item}")
    # tasks.md goes last: a crash part way repeats text and never loses it.
    writes.append((source, old, split.tasks if moving else old))

    for path, before, after in writes:
        if after != before and args.write:
            path.write_bytes(after.encode())
        sizes = f"{len(before.encode())} -> {len(after.encode())}"
        print(f"docs/{path.name}: {sizes} bytes")
    print(f"{split.n_parked} parked, {split.n_completed} completed")
    return 0


def _read(path: Path) -> str:
    return path.read_bytes().decode()


if __name__ == "__main__":
    sys.exit(main())
