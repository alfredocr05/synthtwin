"""A column of numbers past a double's range written in its real scientific form (lane CAT-D, `inside_text.MODE_MAGNITUDE`).

An instrument's magnitudes (`8.732E+300`), most of them past what a double
holds, are published as no statistic and no value, so the description's
twin wrote made-up numbers in no real form (`0000004137`, `005745e400`):
code reading the mantissa and the exponent, or counting how many pass a
double's range, found nothing it could read. The inside record now keeps
the column's one scientific form and how its sizes spread, each size an
exact whole number (no step rounds on one computer otherwise than on
another), and the twin writes each value in that form, past a double's
range exactly where the description's twin's value was. Each guard has a
mutant that turns its case red.
"""

from __future__ import annotations

import random
import re

import pytest

from synthtwin import cli, inside_text, parsing

ROWS = 4000


def _magnitudes(seed: int = 31, low: int = 300, high: int = 320) -> "list[str]":
    draw = random.Random(seed)
    return [f"{draw.uniform(1.0, 9.999):.3f}E+{draw.randint(low, high)}" for _ in range(ROWS)]


def _described(real: "list[str]") -> "list[str]":
    """A stand-in for the description's twin: a number a double holds where the real one is held, one past its range
    where it is not (`005745e400`), each different value its own, the rows sharing one as the real's do."""
    names: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in real:
        if cell not in names:
            held = float(cell) != float("inf")
            names[cell] = f"{len(names):010d}" if held else f"{len(names):06d}e400"
        out += [names[cell]]
    return out


def _zone(real: "list[str]", width: int = 3) -> "dict[str, object]":
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, 11)
    assert entry is not None and entry["form"] == [1, 3, "E", "+", width]
    return inside_text.zone_of({"m": entry})


def test_the_twin_writes_each_value_in_the_real_form_past_a_double_where_its_value_was() -> None:
    real = _magnitudes()
    described = _described(real)
    twin = inside_text.write_column(_zone(real), "m", described, 5)
    assert twin is not None
    assert all(re.fullmatch(r"\d\.\d{3}E\+3[0-2]\d", cell) for cell in twin)
    assert [float(cell) == float("inf") for cell in twin] == [float(cell) == float("inf") for cell in described]
    exponents = sorted(int(cell[-3:]) for cell in twin)
    assert 300 <= exponents[0] and exponents[-1] <= 320
    # ...renamed one for one: as many different values, the rows that shared one still share one.
    assert len(set(twin)) == len(set(described))
    assert sorted(twin.count(value) for value in set(twin)) == sorted(described.count(value) for value in set(described))
    assert inside_text.write_column(_zone(real), "m", described, 5) == twin


def test_a_whole_number_stays_whole() -> None:
    # Exponents 1 to 6 beside three decimals: a value the description's twin wrote whole keeps an exponent of 3 or more.
    real = _magnitudes(32, 1, 6)
    described = [f"{at % 900 + 100}" for at in range(ROWS)]
    twin = inside_text.write_column(_zone(real, 1), "m", described, 5)
    assert twin is not None
    assert all(int(cell.split("E+")[1]) >= 3 for cell in twin)
    assert all(float(cell) == int(float(cell)) for cell in twin)


def test_a_size_just_past_a_double_stays_past_it() -> None:
    # Sizes written to four decimals just past a double's largest (1.7977E+308 to 1.7999E+308), beside sizes it holds:
    # a value past it, written to the form's three decimals, could read as one a double holds (1.797E+308); it is drawn
    # again, never written so.
    draw = random.Random(33)
    real = [f"1.{draw.randint(7977, 7999)}E+308" if at % 2 else f"{draw.uniform(1.0, 9.999):.3f}E+30{draw.randint(0, 7)}"
            for at in range(ROWS)]
    real = [cell if "." in cell and len(cell.split("E")[0]) == 5 else cell for cell in real]
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, 11)
    assert entry is not None
    entry["form"] = [1, 3, "E", "+", 3]
    described = _described(real)
    twin = inside_text.write_column(inside_text.zone_of({"m": entry}), "m", described, 5)
    assert twin is not None
    assert [float(cell) == float("inf") for cell in twin] == [float(cell) == float("inf") for cell in described]


def test_a_column_of_no_one_form_keeps_no_entry() -> None:
    mixed = _magnitudes()[: ROWS // 2] + [f"{at}" for at in range(ROWS // 2)]
    mixed[0] = "1.5e+3"
    assert inside_text.entry_of(mixed[1:] + ["x"] * ROWS, inside_text.MODE_MAGNITUDE, [], None, 11) is None


def test_the_record_routes_a_column_past_a_double_and_never_an_age() -> None:
    block = {"name": "magnitude", "role": "numeric_unrepresentable"}
    assert cli._text_zone_mode(block, "", ())[0] == inside_text.MODE_MAGNITUDE
    assert cli._text_zone_mode({"name": "age_at_visit", "role": "numeric_unrepresentable"}, "", ())[0] == ""


def test_a_size_reads_and_writes_back_exactly() -> None:
    for text in ("8.732E+300", "2.820E+310", "1.000E-05", "9.999E+320"):
        parts = inside_text._magnitude_parts(text)
        assert parts is not None
        key = inside_text._magnitude_key(parts)
        assert key is not None
        written, _exponent = inside_text._key_written(key, 1, 3, "E", "+", len(parts[5]))
        assert float(written) == float(text) or written == text
    assert inside_text._magnitude_key(("", "12", "5", "E", "+", "299")) == inside_text._magnitude_key(
        ("", "1", "25", "E", "+", "300"))


# -- the mutants -----------------------------------------------------------------------------------------


def test_mutant_the_double_s_range_not_read_moves_a_value_past_it(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_held_by_a_double", lambda text: True)
    with pytest.raises(AssertionError):
        test_the_twin_writes_each_value_in_the_real_form_past_a_double_where_its_value_was()


def test_mutant_the_whole_number_rule_off_writes_fractions(monkeypatch: pytest.MonkeyPatch) -> None:
    real_written = inside_text._key_written
    monkeypatch.setattr(inside_text, "_key_written", lambda key, before, after, letter, sign, width: (
        real_written(key, before, after, letter, sign, width)[0], 99))
    with pytest.raises(AssertionError):
        test_a_whole_number_stays_whole()


def test_mutant_no_entry_for_the_column_keeps_the_filler(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_magnitude_entry", lambda cells, keep: None)
    with pytest.raises(AssertionError):
        test_the_twin_writes_each_value_in_the_real_form_past_a_double_where_its_value_was()


def test_no_twin_value_is_a_real_one() -> None:
    # Four figures of mantissa over twenty-one exponents: a value drawn from the real spread meets a real one by chance
    # one draw in ten (the zoo's twin: 2,070 cells, which the five checks read as identifiers); none is kept.
    real = _magnitudes()
    twin = inside_text.write_column(_zone(real), "m", _described(real), 5)
    assert twin is not None
    held = {parsing.merged_key(cell) for cell in real}
    assert not [cell for cell in twin if parsing.merged_key(cell) in held]
