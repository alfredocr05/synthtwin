"""What is taken off between two weighings stays what it is (version 0.1.1, plan P4-D753).

A session of dialysis is written with the weight before it, the weight after it and the litres taken off. From patient to
patient the two weights are one number and inside a patient two: the litres are all that parts them. Read as numbers
that follow one another, the litres were worked out again from the two weights a twin's row had been given, so every
kilogram by which these stood apart from one another came into the litres, and what goes with them (cramps) was lost.

Every table here is invented from a seed. Each test names, in its docstring, the mutant it is red on.
"""

from __future__ import annotations

import datetime
import math
import random

import pytest

import test_inside_pairs as pairs
from synthtwin import inside_relations as R, inside_trajectories as C

NUMBERS = ("before", "after", "taken_off")


def _sessions(persons: int, seed: int = 3) -> pairs.Table:
    """Invented sessions two or three days apart: a dry weight a patient, litres that vary from session to session, both
    weights, a pressure before the session, and cramps, likelier the more is taken off."""
    draw = random.Random(f"sessions-{seed}")
    table: pairs.Table = {name: [] for name in ("person", "seen", "pressure", *NUMBERS, "cramps")}
    for person in range(persons):
        dry, own, high = max(42.0, draw.gauss(78, 15)), max(0.9, draw.gauss(2.1, 0.45)), draw.gauss(146, 14)
        day = datetime.date(2022, 1, 3).toordinal() + draw.randrange(300)
        for _session in range(draw.randint(12, 20)):
            litres = round(max(0.3, own + draw.gauss(0, 0.5)), 1)
            after = round(dry + draw.gauss(0, 0.4), 1)
            top = round(high + 6 * (litres - own) + draw.gauss(0, 9))
            row = (f"{70_000 + person}", datetime.date.fromordinal(day).isoformat(), f"{top}/{round(0.4 * top + 18 + draw.gauss(0, 6))}",
                   f"{after + litres:.1f}", f"{after}", f"{litres}",
                   "Yes" if draw.random() < 1 / (1 + math.exp(3.6 - 1.1 * litres)) else "No")
            for name, cell in zip(table, row, strict=True):
                table[name] += [cell]
            day += draw.choice((2, 2, 3))
    return table


def _inside(table: pairs.Table, name: str) -> float:
    """The spread of a number inside the patients."""
    rows_of: "dict[str, list[float]]" = {}
    for person, cell in zip(table["person"], table[name], strict=True):
        rows_of.setdefault(person, []).append(float(cell))
    left = [value - sum(held) / len(held) for held in rows_of.values() for value in held]
    return math.sqrt(sum(value * value for value in left) / (len(left) - len(rows_of)))


def _cramps(table: pairs.Table) -> float:
    """The log odds of cramps with two and a half litres or more against less."""
    count = {(more, cell): 0.5 for more in (True, False) for cell in ("Yes", "No")}
    for litres, cell in zip(table["taken_off"], table["cramps"], strict=True):
        count[(float(litres) >= 2.5, cell)] += 1
    return math.log(count[(True, "Yes")] / count[(True, "No")]) - math.log(count[(False, "Yes")] / count[(False, "No")])


def _drawn(real: pairs.Table) -> pairs.Table:
    """A twin whose rows the relations zone drew."""
    kinds = {name: R.NUMBER for name in NUMBERS} | {"cramps": R.LABEL}
    return pairs._twin(pairs._zone(real, kinds, {"pressure": pairs.SLASH}, "person"), pairs._shuffled(real, "pressure", *NUMBERS, "cramps"))


def _agree(table: pairs.Table) -> float:
    """The share of rows whose two weights differ by the litres, to two hectograms."""
    return sum(abs(float(before) - float(after) - float(litres)) <= 0.21 for before, after, litres in zip(
        table["before"], table["after"], table["taken_off"], strict=True)) / len(table["before"])


def test_what_is_taken_off_keeps_its_spread_and_what_goes_with_it(monkeypatch: "pytest.MonkeyPatch") -> None:
    """The litres vary inside a patient as in the real table, the cramps go with them, and the two weights differ by them.

    MUTANT, run here: `inside_trajectories.LAID_CARRIED` without a bound and `_in_line_inside` always true, as before."""
    real = _sessions(500)
    drawn = _drawn(real)
    laid, twin = pairs._laid_on(real, drawn)
    assert not [tie for tie in laid["ties"] if tie["column"] == "taken_off"]
    assert 0.8 < _inside(twin, "taken_off") / _inside(real, "taken_off") < 1.25
    assert abs(_cramps(twin) - _cramps(real)) < 0.35, (_cramps(real), _cramps(twin))
    monkeypatch.setattr(C, "LAID_CARRIED", math.inf)
    monkeypatch.setattr(C, "_in_line_inside", lambda _first, _second, _sample: True)
    _before, old = pairs._laid_on(real, drawn)
    assert _agree(twin) > 0.7 and _agree(old) < 0.35, (_agree(drawn), _agree(twin), _agree(old))


def test_two_weights_are_one_number_between_the_patients_and_two_inside_them() -> None:
    real = _sessions(200)
    rows_of: "dict[str, list[int]]" = {}
    for row, person in enumerate(real["person"]):
        rows_of.setdefault(person, []).append(row)
    sample = [*rows_of.values()]
    read = [[float(cell) for cell in real[name]] for name in ("before", "after")]
    assert C._in_line([[*read[0]]], [*read[1]])
    assert not C._in_line_inside([real["before"]], real["after"], sample)
    # ...the same weight in pounds is one number inside them too, and one that never moves there asks nothing.
    assert C._in_line_inside([real["before"]], [f"{2.2046 * float(cell):.1f}" for cell in real["before"]], sample)
    assert C._in_line_inside([real["before"]], ["61.5" for _cell in real["before"]], sample)


def test_what_an_error_of_the_numbers_followed_comes_to() -> None:
    """The litres worked out from two weights of fifteen kilograms' spread carry their errors; the weight after, from the
    weight before and the litres, carries none that matter."""
    held = {"before": [1.0, -1.0, 0.6, -0.6], "after": [0.4, -0.4, 0.0, 0.0], "taken_off": [0.6, -0.6, 0.6, -0.6]}
    wide = {"before": 225.0, "after": 225.0, "taken_off": 0.45}
    assert C._carried(held, {}, wide, "taken_off", ["before", "after"]) > 100 * C.LAID_CARRIED
    assert C._carried(held, {}, wide, "after", ["before", "taken_off"]) < 1.5
    assert C._carried(held, {}, {**wide, "after": 0.0}, "after", ["before"]) == 0.0


def test_the_spread_of_the_patients_levels_counts_their_rows() -> None:
    assert C._levels_spread([1.0, 3.0], [1, 3]) == pytest.approx(0.75)
    assert C._levels_spread([2.0, 2.0], [5, 1]) == 0.0
