"""The rows of a patient in the order of a number that counts from its own date (version 0.1.1, plan P4-D752).

An age in months beside a birth and a visit was written anew from the two dates of its row, while the weight and the
feeding beside it stayed as they were drawn with the older age. Where such a number moves inside the patients, a
patient's rows now take their contents in its order and the dates are placed by it (`inside_dates.rows_by_number`,
`cli._rows_by_number`), so the number stays with all that was drawn beside it.

Every table here is invented from a seed. Each test names, in its docstring, the mutant it is red on.
"""

from __future__ import annotations

import datetime
import math
import pathlib
import random
import typing

import pytest

import test_dates_by_level_whole as W
import test_numbers_in_pace as pace
from synthtwin import inside_dates

START = datetime.date(2016, 1, 1)
MONTH = 30.44


def _children(children: int = 700, seed: int = 4) -> "dict[str, list[str]]":
    """An invented growth clinic: a child's birth and visits four to sixteen weeks apart, its age in months to one
    decimal, a weight that grows fast in the first year and by a fifth of a kilogram a month after, and what it drinks."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ("patient", "born", "seen", "months", "weight", "milk")}
    for child in range(children):
        born = START + datetime.timedelta(draw.randrange(900))
        own = draw.gauss(0, 0.6)
        day = born + datetime.timedelta(draw.randint(3, 25))
        for _visit in range(3 + min(9, round(draw.expovariate(0.25)))):
            months = (day - born).days / MONTH
            weight = 3.4 + 6.0 * (1 - math.exp(-months / 5)) + 0.2 * months + own + draw.gauss(0, 0.25)
            for name, cell in (("patient", f"C{10000 + child}"), ("born", f"{born}"), ("seen", f"{day}"),
                               ("months", f"{math.floor(months * 10 + 0.5) / 10:.1f}"), ("weight", f"{weight:.1f}"),
                               ("milk", "Yes" if draw.random() < 1 / (1 + math.exp((months - 9) / 2)) else "No")):
                out[name] += [cell]
            day += datetime.timedelta(draw.randint(28, 112))
    return out


def _after_a_year(columns: "dict[str, list[str]]") -> float:
    """Kilograms a month of age, among the visits after the first birthday."""
    held = [(float(months), float(weight)) for months, weight in zip(columns["months"], columns["weight"])
            if months and weight and 12 <= float(months) <= 36]
    across, up = sum(x for x, _y in held) / len(held), sum(y for _x, y in held) / len(held)
    return sum((x - across) * (y - up) for x, y in held) / sum((x - across) ** 2 for x, _y in held)


def _mean(columns: "dict[str, list[str]]", name: str) -> float:
    held = [float(cell) for cell in columns[name] if cell]
    return sum(held) / len(held)


def _in_line(columns: "dict[str, list[str]]") -> float:
    """The share of rows whose age is the one its two dates tell, to a tenth of a month."""
    told = [abs((datetime.date.fromisoformat(day) - datetime.date.fromisoformat(born)).days / MONTH - float(months)) <= 0.16
            for born, day, months in zip(columns["born"], columns["seen"], columns["months"]) if born and day and months]
    return sum(told) / len(told)


POLICY = {name: "measurement" for name in ("months", "weight")}


@pytest.mark.parametrize("first", [True, False])
def test_a_childs_weight_goes_with_its_age_and_the_ages_stay(first: bool, tmp_path: pathlib.Path,
                                                             monkeypatch: "pytest.MonkeyPatch") -> None:
    """`synthtwin twin` on the clinic, every finishing step run: a month of age after the first birthday is worth what it is
    in the real table, the ages keep their mean, and each is the one its two dates tell.

    MUTANT, run here: `inside_dates.NUMBERS_FIRST` off, as before: the ages are written anew beside weights of other ages."""
    monkeypatch.setattr(inside_dates, "NUMBERS_FIRST", first)
    real = _children()
    twin = W._read(W._made(tmp_path / "run", monkeypatch, real, {name: "measurement" for name in ("months", "weight")})[0])
    slope = _after_a_year(real)
    assert 0.17 < slope < 0.26
    assert (abs(_after_a_year(twin) - slope) < 0.05) is first, (slope, _after_a_year(twin))
    assert _in_line(twin) > 0.9
    if first:
        assert abs(_mean(twin, "months") - _mean(real, "months")) < 0.05 * _mean(real, "months")
        assert abs(_mean(twin, "weight") - _mean(real, "weight")) < 0.02 * _mean(real, "weight")


def _told(columns: "dict[str, list[str]]", own: "tuple[str, ...]" = ("born",), topped: "tuple[str, ...]" = (),
          twin: "dict[str, list[str]] | None" = None) -> "tuple[list[int], list[str], dict[str, list[str]]] | None":
    """`inside_dates.rows_by_number` with the zone of a table, on the cells of a ``twin`` of it or on its own, by the number
    their rows go by; None where they go by none."""
    held = columns if twin is None else twin
    zone = pace._zone_of(columns, ("born", "seen"), ("milk",))
    people, count = pace._people(held)
    cells = {name: held[name] for name in held if name != "patient"}
    column = inside_dates.number_rows_go_by(zone, own, cells, people, count, topped)
    assert column in ("", "months")
    return inside_dates.rows_by_number(zone, own, column, cells, people, count, 0, topped) if column else None


def test_the_contents_of_a_patients_rows_go_in_the_order_of_its_number() -> None:
    """Each patient's rows take one another's contents, none twice and none of another patient, the ages rising by date."""
    real = _children(400)
    mixed = pace._apart(real, ("months",))
    told = _told(real, twin=mixed)
    assert told is not None
    takes, beside, moved = told
    people, _count = pace._people(mixed)
    assert sorted(takes) == [*range(len(takes))] and all(people[row] == people[other] for row, other in enumerate(takes))
    assert takes != [*range(len(takes))]
    assert {"born", "seen"} <= set(beside) and "months" not in beside and set(moved) <= {"born", "seen"}
    lines: "dict[int, list[tuple[str, float]]]" = {}
    seen = moved["seen"] if "seen" in moved else mixed["seen"]
    for row, person in enumerate(people):
        lines.setdefault(person, []).append((seen[row], float(mixed["months"][takes[row]])))
    rising = [a[1] <= b[1] for line in lines.values() for a, b in zip(sorted(line), sorted(line)[1:])]
    assert sum(rising) > 0.97 * len(rising)


def test_a_number_that_moves_between_the_patients_is_left_as_it_was() -> None:
    """A grown patient's age in years, a number the description caps, and a table without a patient's own date.

    MUTANT: `inside_dates.PACE_INSIDE` nought: the grown patients' rows are placed by their age in years."""
    draw = random.Random("grown")
    real = _children(400)
    assert _told(real, topped=("months",)) is None and _told(real, own=()) is None
    grown = dict(real)
    years = {person: draw.randint(20, 80) for person in set(real["patient"])}
    grown["born"] = [f"{datetime.date.fromisoformat(cell) - datetime.timedelta(round(365.25 * years[person]))}"
                     for person, cell in zip(real["patient"], real["born"])]
    grown["months"] = [f"{math.floor((datetime.date.fromisoformat(day) - datetime.date.fromisoformat(born)).days / 365.25 * 10 + 0.5) / 10:.1f}"
                       for born, day in zip(grown["born"], grown["seen"])]
    zone = pace._zone_of(grown, ("born", "seen"), ("milk",))
    assert any(rule["column"] == "months" for rule in typing.cast("list[dict[str, object]]", zone["durations"]))
    assert _told(grown) is None


def test_how_much_of_a_number_moves_inside_the_patients() -> None:
    rows_of = [[0, 1], [2, 3], [4]]
    assert inside_dates._moves_inside([1.0, 1.0, 5.0, 5.0, None], rows_of) == 0.0
    assert inside_dates._moves_inside([1.0, 5.0, 1.0, 5.0, None], rows_of) == 1.0
    assert abs(inside_dates._moves_inside([0.0, 2.0, 4.0, 6.0, None], rows_of) - 0.2) < 1e-12
    assert inside_dates._moves_inside([None, None, None, None, None], rows_of) == 0.0
