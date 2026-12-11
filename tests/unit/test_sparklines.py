"""Word-sized graphics: what each move of the writing-with-data-graphics skill must hold.

The module writes SVG and HTML as text, so every test parses the markup and reads the
geometry back. Nothing is rendered: whether a figure reads well is a person's call.
"""

import xml.etree.ElementTree as ET

import pytest

from src.myproject.utils.sparklines import ACCENT, SECOND_ACCENT, prose, short_stack, sparkline, table, tied

SVG = {"s": "http://www.w3.org/2000/svg"}


def parse(markup) -> ET.Element:
    return ET.fromstring(str(markup))


def points(svg: ET.Element) -> list[tuple[float, float]]:
    return [tuple(map(float, pair.split(","))) for pair in svg.find("s:polyline", SVG).get("points").split()]


def tags(svg: ET.Element) -> list[str]:
    return [child.tag.split("}")[1] for child in svg]


# --- the line ---------------------------------------------------------------


def test_the_line_has_one_vertex_per_value_with_heights_in_proportion():
    ys = [y for _, y in points(parse(sparkline([0, 5, 10, 5])))]
    assert len(ys) == 4
    assert ys[0] > ys[1] > ys[2] and ys[1] == ys[3], "a greater value sits higher (SVG y grows downward)"
    assert abs((ys[0] - ys[1]) - (ys[1] - ys[2])) < 1e-6, "equal steps in the data are equal steps on the page"


def test_the_line_is_wordlike_and_all_data():
    svg = parse(sparkline([3, 1, 4, 1, 5, 9, 2, 6]))
    line = svg.find("s:polyline", SVG)
    assert svg.get("height") == "1em", "as tall as the type"
    assert line.get("stroke") == "currentColor" and line.get("fill") == "none", "in the ink of the text"
    assert tags(svg) == ["polyline"], "no frame, no axis, no tick"


def test_values_are_spread_evenly_left_to_right():
    xs = [x for x, _ in points(parse(sparkline([1, 2, 3, 4, 5])))]
    assert xs == sorted(xs) and len({round(b - a, 6) for a, b in zip(xs, xs[1:], strict=False)}) == 1


def test_a_flat_series_draws_a_level_line_and_an_empty_one_is_refused():
    ys = {y for _, y in points(parse(sparkline([7, 7, 7])))}
    assert len(ys) == 1
    with pytest.raises(ValueError, match="no values"):
        sparkline([])


def test_a_single_value_is_one_vertex_at_the_middle_and_a_band_given_high_first_is_the_same_band():
    (x, y), = points(parse(sparkline([5])))
    assert (x, y) == (200.0, 50.0), "centred in the shortest line, four line-heights long"
    one, other = parse(sparkline([1, 9], band=(2, 6))), parse(sparkline([1, 9], band=(6, 2)))
    assert one.find("s:rect", SVG).attrib == other.find("s:rect", SVG).attrib


# --- the tie, and low and high ----------------------------------------------


def marks(svg: ET.Element) -> list[tuple[float, float, str]]:
    return [(float(c.get("cx")), float(c.get("cy")), c.get("fill")) for c in svg.findall("s:circle", SVG)]


def test_a_mark_sits_on_its_vertex_in_the_colour_given():
    values = [4, 8, 6, 2, 9, 5]
    svg = parse(sparkline(values, marks={"last": "red"}))
    assert marks(svg) == [(*points(svg)[-1], "red")]


def test_marks_name_the_first_last_low_and_high_or_any_index():
    values = [4, 8, 6, 2, 9, 5]
    svg = parse(sparkline(values, marks={"first": "red", "last": "red", "low": "blue", "high": "blue", 1: "green"}))
    pts = points(svg)
    assert sorted(marks(svg)) == sorted(
        [(*pts[0], "red"), (*pts[5], "red"), (*pts[3], "blue"), (*pts[4], "blue"), (*pts[1], "green")]
    )


def test_a_mark_off_the_series_is_refused():
    with pytest.raises(ValueError, match="mark"):
        sparkline([1, 2, 3], marks={7: "red"})
    with pytest.raises(ValueError, match="mark"):
        sparkline([1, 2, 3], marks={"middle": "red"})


def test_a_tied_number_carries_the_colour_of_its_mark_and_reads_plain_without_it():
    number = tied("6.6", "red")
    span = parse(number)
    assert span.tag == "span" and span.text == "6.6" and "color:red" in span.get("style")
    assert number.plain == "6.6"


def test_text_handed_to_a_tie_is_escaped():
    assert "<b>" not in tied("<b>6.6</b>", "red") and tied("<b>6.6</b>", "red").plain == "<b>6.6</b>"
    assert list(parse(tied("1", 'red" onload="x')).attrib) == ["style"], "a colour cannot add an attribute"
    assert list(parse(sparkline([1, 2], marks={"last": 'red" onload="x'})).find("s:circle", SVG).attrib) == ["cx", "cy", "r", "fill"]


def test_the_accent_has_a_name_so_no_caller_types_a_colour():
    svg = parse(sparkline([4, 8, 6, 2], marks=["first", "last"]))
    assert [fill for _, _, fill in marks(svg)] == [ACCENT, ACCENT], "places given without a colour take the accent"
    assert f"color:{ACCENT}" in parse(tied("6.6")).get("style"), "and so does a number tied to them"
    assert ACCENT != SECOND_ACCENT and all(c.startswith("#") and len(c) == 7 for c in (ACCENT, SECOND_ACCENT))


def test_a_second_tie_takes_the_second_accent_by_name():
    svg = parse(sparkline([4, 8, 2, 6], marks={"last": ACCENT, "low": SECOND_ACCENT, "high": SECOND_ACCENT}))
    assert sorted(fill for _, _, fill in marks(svg)) == sorted([ACCENT, SECOND_ACCENT, SECOND_ACCENT])


# --- the band, and a shared scale -------------------------------------------


def test_the_band_lies_behind_the_line_between_the_heights_of_its_two_values():
    with_band = parse(sparkline([1, 9, 2, 6], band=(2, 6), scale=(0, 10)))
    marked = parse(sparkline([2, 6, 2, 6], scale=(0, 10)))
    rect = with_band.find("s:rect", SVG)
    top, bottom = float(rect.get("y")), float(rect.get("y")) + float(rect.get("height"))
    assert (bottom, top) == (points(marked)[0][1], points(marked)[1][1])
    assert tags(with_band)[0] == "rect", "drawn first, so the line sits on top of it"
    assert rect.get("fill") == "currentColor", "the text's own ink, so the band is grey on a light page and on a dark one"
    assert 0.18 <= float(rect.get("fill-opacity")) <= 0.25, "light enough to sit behind the line, strong enough to see on a dark page"
    assert float(rect.get("x")) == 0 and float(rect.get("width")) == float(with_band.get("viewBox").split()[2])


def test_a_band_wider_than_the_data_is_shown_whole():
    svg = parse(sparkline([4, 5, 6], band=(0, 10)))
    rect = svg.find("s:rect", SVG)
    top, bottom = float(rect.get("y")), float(rect.get("y")) + float(rect.get("height"))
    assert all(top < y < bottom for _, y in points(svg))


def test_one_scale_puts_equal_values_at_equal_heights_in_two_lines():
    one, other = parse(sparkline([1, 5], scale=(0, 10))), parse(sparkline([5, 9], scale=(0, 10)))
    assert points(one)[1][1] == points(other)[0][1]


def test_a_value_off_the_stated_scale_is_refused():
    with pytest.raises(ValueError, match="scale"):
        sparkline([1, 5, 11], scale=(0, 10))


# --- the length -------------------------------------------------------------


def width(markup) -> float:
    return float(parse(markup).get("width").removesuffix("em"))


def test_the_length_is_the_lines_total_rise_and_fall_so_slopes_average_one_to_one():
    up_and_down_three_times = [0, 10, 0, 10, 0, 10, 0]
    assert width(sparkline(up_and_down_three_times)) == 6.0


def test_the_length_stays_between_four_and_fourteen_line_heights():
    assert width(sparkline([1, 2, 3, 4])) == 4.0, "one steady rise would be a square; a word is several times longer than it is tall"
    assert width(sparkline([0, 10] * 40)) == 14.0, "Tufte's table gives each line 14 letterspaces"


def test_a_stated_length_wins_so_the_rows_of_a_stack_can_share_one():
    assert width(sparkline([0, 10, 0, 10], width=5)) == 5.0


# --- the short stack --------------------------------------------------------


def test_a_short_stack_sets_the_upper_bound_over_the_lower_after_the_estimate():
    stack = short_stack(-0.004, 0.014, 0.011)
    root = parse(stack)
    upper, lower = [span.text for span in root.find("span")]
    assert root.text == "\u22120.004" and (upper, lower) == ("+0.014", "\u22120.011")
    assert stack.plain == "-0.004 (+0.014, -0.011)"


def test_unequal_bounds_stay_unequal_and_the_format_is_the_callers():
    assert short_stack(0.382, 0.021, 0.02, fmt="{:.0%}").plain == "38% (+2%, -2%)"
    assert short_stack(5, 25, 28, fmt="{:d}").plain == "5 (+25, -28)"


def test_a_bound_is_a_distance_and_cannot_be_negative():
    with pytest.raises(ValueError, match="distance"):
        short_stack(1.0, -0.1, 0.1)


# --- the sentence -----------------------------------------------------------


def test_a_sentence_holds_a_graphic_as_markup_and_everything_else_as_text():
    line = sparkline([1, 3, 2])
    said = prose("Glucose {line} is {now} & rising <fast>.", line=line, now=tied("6.6", "red"))
    assert str(line) in said and str(tied("6.6", "red")) in said
    assert "&amp; rising &lt;fast&gt;" in said and said.startswith("<p") and said.endswith("</p>")


def test_a_plain_part_is_escaped_and_a_format_is_honoured():
    said = prose("{name} scored {score:.2f}.", name="<Old Mill>", score=0.4567)
    assert "&lt;Old Mill&gt; scored 0.46." in said
    assert said.plain == "<Old Mill> scored 0.46."


def test_the_plain_sentence_is_whole_without_its_graphics():
    said = prose(
        "The total rises from {a} {line} to {b}, and is {now} today.",
        a="0.55", b="0.76", line=sparkline([1, 2, 3]), now=short_stack(0.696, 0.02, 0.03),
    )
    assert said.plain == "The total rises from 0.55 to 0.76, and is 0.696 (+0.020, -0.030) today."


# --- the table: a stack, or a column of history -----------------------------


def test_a_table_has_no_frame_and_keeps_graphics_as_markup():
    line = sparkline([1, 3, 2])
    made = table([["glucose", line, tied("6.6", "red")], ["<respiration>", sparkline([2, 2, 5]), 12]], header=["", "80 readings", "now"])
    root = parse(made)
    assert root.tag == "table" and "border" not in root.attrib and "border:none" in root.get("style").replace(" ", "")
    assert len(root.findall(".//tr")) == 3 and len(root.findall(".//{http://www.w3.org/2000/svg}svg")) == 2
    assert "&lt;respiration&gt;" in made
    assert all("border" not in (cell.get("style") or "") or "border:none" in cell.get("style").replace(" ", "") for cell in root.iter("td"))


def test_the_plain_table_lines_up_its_words_and_numbers():
    made = table([["glucose", sparkline([1, 3, 2]), tied("6.6", "red")], ["respiration", sparkline([2, 2, 5]), 12]])
    assert made.plain.splitlines() == ["glucose      6.6", "respiration  12"]


def test_rows_have_air_between_them_so_one_line_does_not_run_into_the_next():
    made = parse(table([["a", sparkline([1, 2])], ["b", sparkline([2, 1])]]))
    for cell in made.iter("td"):
        top, _, bottom, _ = cell.get("style").split("padding:")[1].split(";")[0].split()
        assert float(top.removesuffix("em")) > 0 and float(bottom.removesuffix("em")) > 0


def test_rows_of_unequal_length_are_refused():
    with pytest.raises(ValueError, match="cells"):
        table([["a", 1], ["b"]])


# --- light pages and dark ones ----------------------------------------------


def contrast(colour: str, page: str) -> float:
    """The WCAG contrast ratio of two #rrggbb colours."""
    def luminance(code: str) -> float:
        parts = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    lighter, darker = sorted((luminance(colour), luminance(page)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


@pytest.mark.parametrize("accent", [ACCENT, SECOND_ACCENT])
def test_an_accent_reads_on_a_white_page_and_on_a_dark_one(accent):
    assert contrast(accent, "#ffffff") >= 3.8 and contrast(accent, "#1e1e1e") >= 3.8, (
        "one colour for both pages: no single hue reaches much past 4 on each, "
        "and a print red falls near 2 on the dark one"
    )


def test_a_mark_is_large_enough_to_find():
    svg = parse(sparkline([4, 8, 6, 2], marks=["last"]))
    radius, height = float(svg.find("s:circle", SVG).get("r")), float(svg.get("viewBox").split()[3])
    assert 0.10 <= radius / height <= 0.14, "about three pixels across at ordinary type, never taller than the line's padding allows"
    assert all(radius <= y <= height - radius for _, y, _ in marks(parse(sparkline([0, 10], marks=["first", "last"])))), "a mark at an extreme is not cut off"


# --- what a notebook and a careless caller meet ------------------------------


def test_everything_made_shows_itself_in_a_notebook_as_its_own_markup():
    line = sparkline([1, 3, 2])
    for made in (line, tied("6.6"), short_stack(1.0, 0.1, 0.2), prose("Now {line}.", line=line), table([["a", line]])):
        assert made._repr_html_() == str(made), "a front end shows a cell's last value by calling this"


def test_a_brace_that_names_no_part_is_refused_by_name():
    with pytest.raises(ValueError, match="'line'"):
        prose("Glucose {line} is {now}.", now="6.6")


def test_a_value_that_is_not_a_finite_number_is_refused():
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finite"):
            sparkline([1.0, bad, 3.0])


def test_a_table_with_no_rows_is_refused():
    with pytest.raises(ValueError, match="no rows"):
        table([])


# --- uneven spacing: reported back by the first repo to adopt the example -----


def test_values_sit_where_at_puts_them_when_they_are_not_evenly_spaced():
    xs = [x for x, _ in points(parse(sparkline([3.0, 2.0, 1.0], at=[0.0, 0.1, 1.0], width=4)))]
    assert abs((xs[1] - xs[0]) / (xs[2] - xs[0]) - 0.1) < 1e-3, "a tenth of the way along the input is a tenth of the way along the line"


def test_at_must_give_one_increasing_place_per_value():
    for bad in ([0.0, 1.0], [0.0, 2.0, 1.0], [0.0, 0.0, 1.0]):
        with pytest.raises(ValueError, match="increasing place"):
            sparkline([3.0, 2.0, 1.0], at=bad)


# --- a missing value: reported back by the first repo to adopt the example ----


def segments(svg: ET.Element) -> list[list[tuple[float, float]]]:
    return [[tuple(map(float, pair.split(","))) for pair in line.get("points").split()] for line in svg.findall("s:polyline", SVG)]


def test_a_missing_value_breaks_the_line_and_keeps_its_place():
    whole = segments(parse(sparkline([2, 2, 0, -5, -5], scale=(-5, 2), width=4)))[0]
    left, right = segments(parse(sparkline([2, 2, None, -5, -5], scale=(-5, 2), width=4)))
    assert left == whole[:2] and right == whole[3:], "the line stops before the gap and starts again after it, where it would have been"


def test_the_low_the_high_and_the_length_are_read_from_the_values_that_exist():
    svg = parse(sparkline([4, 5, None, 8, 2, None, 6, 7], marks={"low": ACCENT, "high": SECOND_ACCENT}))
    assert len(segments(svg)) == 3 and len(marks(svg)) == 2
    assert width(sparkline([0, 10, None, 0, 10, 0, 10, 0])) == 5.0, "the jump across a gap is not travel: nothing was drawn there"


def test_a_lone_value_between_two_gaps_is_drawn_as_a_point_so_it_is_not_lost():
    svg = parse(sparkline([1, None, 5, None, 3]))
    assert len(svg.findall("s:circle", SVG)) == 3 and not svg.findall("s:polyline", SVG)


def test_a_mark_on_a_missing_value_and_a_line_of_nothing_are_refused():
    with pytest.raises(ValueError, match="mark"):
        sparkline([1, None, 3], marks=[1])
    with pytest.raises(ValueError, match="no values"):
        sparkline([None, None])
