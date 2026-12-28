"""Gate file of plan P4-D758 (version 0.1.1): no real long number stands in a column of words answered as an identifier.

THE FAULT. A column of words held as record numbers (implants, each with its lot; addresses with their postal code) is
written in its real layouts, its words made up. A run of `inside_text.OPENING_RUN` figures or more was kept off the real
by its first figure alone; where the real runs of its width open with all nine figures none was left, and a number that
eleven people or more share was written as it stands, on more than one row in two of an invented table of implants.

WHAT IT HOLDS (red with `inside_text._off_the_long` returning its number as it came):
* no made-up cell holds a real long number of the column, at the width the real ones have, whoever shares it;
* nor a real latitude or longitude, a number with a long part behind its point, whoever shares it (red with
  `inside_text._off_the_fractions` returning its number as it came);
* a column whose long numbers leave a first figure free keeps no filter, and its record is the one it had.
"""

from __future__ import annotations

import random
import re

import pytest

from synthtwin import inside_text

ROWS = 6000
THINGS = ("SCREW CORTICAL", "PLATE LOCKING", "ANCHOR SUTURE", "CEMENT BONE", "MESH HERNIA", "STENT URETERAL")


def _lots(draw: random.Random, width: int, opens: str) -> "list[str]":
    return [opens[each % len(opens)] + "".join(draw.choice("0123456789") for _ in range(width - 1)) for each in range(180)]


def _implants(width: int, opens: str = "123456789") -> "list[str]":
    draw = random.Random(width)
    names = [f"{draw.choice(THINGS)} LOT {lot}" for lot in _lots(draw, width, opens)]
    return [draw.choice(names) for _row in range(ROWS)]


def _addresses() -> "list[str]":
    draw = random.Random(3)
    codes = _lots(draw, 5, "123456789")
    return [f"{draw.randrange(100, 999)} {draw.choice(THINGS).title()} St, {draw.choice(codes)}" for _row in range(ROWS)]


def _written(real: "list[str]") -> "tuple[dict[str, object], list[str]]":
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], [row // 2 for row in range(ROWS)], 11, None, True, True)
    assert entry is not None
    draw = random.Random(9)
    filler = ["x" * len(each) + f"{row:05d}" for row, each in enumerate(real)]
    draw.shuffle(filler)
    made = inside_text.write_column(inside_text.zone_of({"thing": entry}), "thing", filler, 5)
    assert made is not None
    return entry, made


def _runs(cells: "list[str]") -> "set[str]":
    return {run for cell in cells for run in re.findall(r"[0-9]+", cell) if len(run) >= inside_text.OPENING_RUN}


@pytest.mark.parametrize("real", [_implants(5), _implants(6), _implants(7), _addresses()],
                         ids=["lots of five", "lots of six", "lots of seven", "postal codes in addresses"])
def test_no_real_long_number_is_written(real: "list[str]") -> None:
    entry, made = _written(real)
    assert inside_text.LONG_RUNS in entry
    runs = _runs(made)
    assert len(runs) > 100, "the made-up cells hold long numbers of their own"
    assert not runs & _runs(real)
    assert {len(run) for run in runs} == {len(run) for run in _runs(real)}


def test_a_column_with_a_first_figure_free_is_as_it_was() -> None:
    entry, made = _written(_implants(6, "12345678"))
    assert inside_text.LONG_RUNS not in entry
    assert _runs(made) and not _runs(made) & _runs(_implants(6, "12345678"))


def _coordinates() -> "list[str]":
    draw = random.Random(8)
    homes = [f"HOME STANDS AT {draw.uniform(41, 42):.5f} {-draw.uniform(91, 92):.5f}" for _home in range(60)]
    return [draw.choice(homes) for _row in range(ROWS)]


def test_no_real_latitude_or_longitude_is_written() -> None:
    real = _coordinates()
    entry, made = _written(real)
    assert inside_text.LONG_FRACTIONS in entry
    theirs = {number for cell in real for number in re.findall(r"[0-9]+[.][0-9]+", cell)}
    numbers = {number for cell in made for number in re.findall(r"[0-9]+[.][0-9]+", cell)}
    assert len(numbers) > 100, "the made-up cells hold coordinates of their own"
    assert not numbers & theirs
    assert {len(number.split(".")[1]) for number in numbers} == {5}
