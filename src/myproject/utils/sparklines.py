"""Word-sized graphics as markup: a worked example for the writing-with-data-graphics skill.

Adoption is optional. A repo may copy this file, change it, or build a better one; the
skill describes the moves and this is one way to make them. It needs nothing outside the
standard library: a sparkline is a short piece of SVG in the colour of the text around it.
"""

import math
import re
from collections.abc import Mapping, Sequence
from html import escape
from string import Formatter

HEIGHT = 100.0  # the drawing's own units: one line of type is 100 high
PAD = 12.0  # room above, below and beside the line, so a mark at an extreme is not cut off
DOT = 11.0  # a mark's radius: about three pixels across at ordinary type
SPECK = 4.0  # the radius of a value that stands alone between two gaps, drawn so it is not lost
BAND_OPACITY = (
    0.2  # the band is the text's ink at this strength: grey on a light page and on a dark one
)
SHORTEST, LONGEST = 4.0, 14.0  # a line's length in line-heights when the caller names none
BOUND_SIZE = 0.65  # a short stack's bounds, as a share of the estimate's type size

# The only colours. An accent ties a marked point to the number it stands for and means nothing
# else: never good or bad. Callers use these names; a notebook or a report types no colour.
# Each is a middle tone chosen to read on a white page and a dark one (contrast near 4 on both);
# a red made for print falls near 2 on a dark page. The line and the band need no such care: they
# take the text's own ink.
ACCENT = "#e03e36"  # the first tie: the reading the sentence is about
SECOND_ACCENT = "#2f7fc1"  # a second tie where the content needs one, such as a line's low and high


class Markup(str):
    """Text that is already HTML. A notebook shows it; `plain` is what a reader without one gets."""

    plain: str = ""

    def _repr_html_(self) -> str:
        return str(self)


def _number(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def _markup(text: str, plain: str = "") -> Markup:
    made = Markup(text)
    made.plain = plain
    return made


def tied(text: str, colour: str = ACCENT) -> Markup:
    """A number in the colour of its mark on the line, so the eye joins the two."""
    return _markup(
        f'<span style="color:{escape(colour, quote=True)}">{escape(str(text))}</span>',
        plain=str(text),
    )


Marks = (
    Mapping[int | str, str] | Sequence[int | str]
)  # places with their colours, or places that take ACCENT


def _positions(values: Sequence[float | None], marks: Marks) -> dict[int, str]:
    """Each mark's index. "low" and "high" are the first least and first greatest value."""
    real = [value for value in values if value is not None]
    named = {
        "first": 0,
        "last": len(values) - 1,
        "low": values.index(min(real)),
        "high": values.index(max(real)),
    }
    found = {}
    for where, colour in (
        marks.items() if isinstance(marks, Mapping) else dict.fromkeys(marks, ACCENT).items()
    ):
        index = named[where] if isinstance(where, str) and where in named else where
        if not isinstance(index, int) or not 0 <= index < len(values):
            raise ValueError(f"mark {where!r} is not on a series of {len(values)} values")
        if values[index] is None:
            raise ValueError(f"mark {where!r} falls on a missing value")
        found[index] = colour
    return found


def sparkline(
    values: Sequence[float | None],
    *,
    marks: Marks | None = None,
    band: tuple[float, float] | None = None,
    scale: tuple[float, float] | None = None,
    width: float | None = None,
    at: Sequence[float] | None = None,
) -> Markup:
    """One line of type high, one vertex per value, heights in proportion.

    `marks` names places on the line: an index, or "first", "last", "low", "high". A list of
    places takes ACCENT, as `tied()` does for the number a place stands for. A second tie is a
    dict from place to ACCENT or SECOND_ACCENT, with the same name given to its `tied()` number.
    `band` is a pair of values, a normal range, drawn as a light grey field behind the line.
    `scale` is the least and greatest value the height stands for; give one scale to every
    row of a stack whose heights a reader will compare. Left out, it is the data's own range,
    widened to hold the band.
    A value of None is a missing reading: the line stops before it and starts again after it,
    and a value alone between two gaps is drawn as a small point.
    `at` gives each value's place along the line where the values are not evenly spaced: one
    increasing number per value, such as the input each was solved at. The first repo to adopt
    this example had it and reported it back.
    `width` is the length in line-heights. Left out, it is the line's total rise and fall,
    which sets its slopes at about one to one (lumpy, not spiky and not flat), kept between
    SHORTEST and LONGEST. The floor is four line-heights: a steady rise banked to one in one is
    a square, and the first notebooks found a line of two too short to read as a line.
    """
    values = list(values)
    real = [value for value in values if value is not None]
    if len(real) == 0:
        raise ValueError("no values to draw")
    if not all(math.isfinite(value) for value in real):
        raise ValueError(
            "every value must be a finite number; "
            "give a missing reading as None, and say so beside the line"
        )
    dots = _positions(values, marks or {})
    places = [float(i) for i in range(len(values))] if at is None else list(at)
    if len(places) != len(values) or any(b <= a for a, b in zip(places, places[1:], strict=False)):
        raise ValueError("at gives one increasing place per value")
    least, greatest = scale or (min([*real, *(band or ())]), max([*real, *(band or ())]))
    if not all(least <= value <= greatest for value in real):
        raise ValueError(f"a value lies off the scale {least} to {greatest}")
    span = greatest - least
    if width is None:
        drawn = [
            (a, b)
            for a, b in zip(values, values[1:], strict=False)
            if a is not None and b is not None
        ]
        travel = sum(abs(b - a) for a, b in drawn) / span if span else 0.0
        width = min(LONGEST, max(SHORTEST, travel))
    full = HEIGHT * width

    def x(i: int) -> float:
        if len(values) == 1:
            return full / 2
        return PAD + (places[i] - places[0]) * (full - 2 * PAD) / (places[-1] - places[0])

    def y(value: float) -> float:
        return HEIGHT / 2 if span == 0 else PAD + (greatest - value) * (HEIGHT - 2 * PAD) / span

    spot = {i: f"{_number(x(i))},{_number(y(v))}" for i, v in enumerate(values) if v is not None}

    def circle(i: int, radius: float, colour: str) -> str:
        cx, cy = spot[i].split(",")
        return f'<circle cx="{cx}" cy="{cy}" r="{_number(radius)}" fill="{colour}"/>'

    circles = "".join(circle(i, DOT, escape(colour, quote=True)) for i, colour in dots.items())
    field = ""
    if band:
        top, bottom = y(max(band)), y(min(band))
        field = (
            f'<rect x="0" y="{_number(top)}" width="{_number(full)}" '
            f'height="{_number(bottom - top)}" fill="currentColor" fill-opacity="{BAND_OPACITY}"/>'
        )
    runs: list[list[int]] = []  # the indices of each unbroken stretch: a missing value ends one
    for i, value in enumerate(values):
        if value is None:
            continue
        if runs and runs[-1][-1] == i - 1:
            runs[-1].append(i)
        else:
            runs.append([i])
    stroke = 'fill="none" stroke="currentColor" stroke-width="1" vector-effect="non-scaling-stroke"'
    lines = "".join(
        f'<polyline points="{" ".join(spot[i] for i in run)}" {stroke}/>'
        if len(run) > 1 or len(values) == 1
        else circle(run[0], SPECK, "currentColor")
        for run in runs
    )
    return Markup(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_number(full)} {_number(HEIGHT)}" '
        f'width="{_number(width)}em" height="1em" style="vertical-align:-0.15em;overflow:visible">'
        f"{field}{lines}{circles}</svg>"
    )


def short_stack(estimate: float, plus: float, minus: float, *, fmt: str = "{:.3f}") -> Markup:
    """An estimate with its bounds set small after it, the upper over the lower.

    `plus` and `minus` are distances above and below the estimate, and need not be equal.
    Say once, in the sentence, what the bounds are: a level, a range of draws, a standard error.
    """
    if plus < 0 or minus < 0:
        raise ValueError("a bound is a distance from the estimate, and cannot be negative")
    middle, upper, lower = fmt.format(estimate), "+" + fmt.format(plus), "-" + fmt.format(minus)
    typeset = [escape(text).replace("-", "−") for text in (middle, upper, lower)]
    return _markup(
        f'<span style="white-space:nowrap">{typeset[0]}'
        f'<span style="display:inline-flex;flex-direction:column;font-size:{BOUND_SIZE}em;'
        f'line-height:1.05;vertical-align:middle;margin-left:0.15em">'
        f"<span>{typeset[1]}</span><span>{typeset[2]}</span></span></span>",
        plain=f"{middle} ({upper}, {lower})",
    )


def _cell(value: object, spec: str = "") -> tuple[str, str]:
    """A value as (markup, plain). Markup passes through; the rest is formatted, then escaped."""
    if isinstance(value, Markup):
        return str(value), value.plain
    text = format(value, spec)
    return escape(text), text


def prose(sentence: str, **parts: object) -> Markup:
    """Fill the braces in `sentence`. A graphic goes in as markup; anything else is escaped as text.

    The result's `plain` is the same sentence without its graphics, for a reader with no front end.
    """
    shown, plain = [], []
    for literal, name, spec, _ in Formatter().parse(sentence):
        shown.append(escape(literal))
        plain.append(literal)
        if name is not None:
            if name not in parts:
                raise ValueError(f"the sentence names {name!r} and no such part was given")
            markup, text = _cell(parts[name], spec or "")
            shown.append(markup)
            plain.append(text)
    tidy = re.sub(r" +([.,;:])", r"\1", re.sub(r" {2,}", " ", "".join(plain))).strip()
    return _markup(f'<p style="margin:0.4em 0">{"".join(shown)}</p>', plain=tidy)


def table(rows: Sequence[Sequence[object]], *, header: Sequence[object] | None = None) -> Markup:
    """Rows of words, numbers and graphics with no frame: a stack, or a column of history.

    The plain form lines the words and numbers up and leaves out a column that held only graphics.
    """
    if len(rows) == 0:
        raise ValueError("no rows to set")
    every = [list(row) for row in ([header] if header else []) + list(rows)]
    if len({len(row) for row in every}) > 1:
        raise ValueError("every row must have the same number of cells")
    cells = [[_cell(value) for value in row] for row in every]
    # the vertical padding is air, so two lines never read as one
    bare = 'style="border:none;background:none;padding:0.15em 0.8em 0.15em 0;text-align:left"'
    body = "".join(
        '<tr style="border:none;background:none">'
        + "".join(f"<td {bare}>{markup}</td>" for markup, _ in row)
        + "</tr>"
        for row in cells
    )
    kept = [i for i in range(len(cells[0])) if any(row[i][1] for row in cells)]
    widths = {i: max(len(row[i][1]) for row in cells) for i in kept}
    lines = ["  ".join(row[i][1].ljust(widths[i]) for i in kept).rstrip() for row in cells]
    return _markup(
        f'<table style="border:none;border-collapse:collapse">{body}</table>',
        plain="\n".join(lines),
    )
