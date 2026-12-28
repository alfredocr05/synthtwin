"""Gate file of plan P4-D737: a number keeps its own shape in each level of a label that holds much of its spread.

THE CLASS. The relations zone draws a number as its label's mean on the normal scores and one spread for every level.
Where the levels stand well apart that one spread is wrong for each: of an invented table's visits for fever, one in
twenty was written with a normal temperature, and the fever's effect read 1.93 degrees for 2.09. Version 0.1.0 had
2.09, because it took the complaint for the name of a test, which the rule of plan P4-D702 no longer does.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random
import types
import typing

import pytest

from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile

ROWS = 20_000
COMPLAINTS = ("injury", "fever", "abdominal pain", "chest pain", "headache", "weakness", "laceration", "rare one")
WEIGHTS = (18, 17, 17, 14, 12, 11, 10.6, 0.4)


def _visits(shift: float, seed: int = 737) -> "dict[str, list[str]]":
    """Emergency visits: an age, a complaint, a temperature ``shift`` higher in fever and rising a little with age."""
    draw = random.Random(seed)
    columns: "dict[str, list[str]]" = {"age": [], "complaint": [], "temperature": []}
    for complaint in draw.choices(COMPLAINTS, WEIGHTS, k=ROWS):
        age = draw.randrange(18, 90)
        warm = 98.3 + (shift if complaint == "fever" else 0.0) + 0.01 * (age - 54) + draw.gauss(0, 0.6)
        columns["age"] += [f"{age}"]
        columns["complaint"] += [complaint]
        columns["temperature"] += [f"{warm:.1f}"]
    return columns


def _zone(columns: "dict[str, list[str]]") -> "dict[str, object]":
    sample = R.sample_rows(ROWS)
    kinds = {"age": R.NUMBER, "complaint": R.LABEL, "temperature": R.NUMBER}
    encoded = [R.encode(R.ColumnSpec(name, at, kinds[name], 0, tuple(sorted(set(cells))) if kinds[name] == R.LABEL else (),
                                     ""), cells, sample, None) for at, (name, cells) in enumerate(columns.items())]
    return R.fit_zone([one for one in encoded if one is not None], len(sample), len(sample))


def _entry(zone: "dict[str, object]", name: str) -> "dict[str, typing.Any]":
    return next(entry for entry in typing.cast("list[dict[str, typing.Any]]", zone["columns"]) if entry["name"] == name)


def _twin(zone: "dict[str, object]", columns: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """A twin's cells: the table's own cells of each column in another order, dealt again by the zone."""
    held = {}
    for name, cells in columns.items():
        mixed = list(cells)
        random.Random(f"mixed-{seed}-{name}").shuffle(mixed)
        held[name] = twinstore.held_column(mixed)
    drawn = R.draw_columns(zone, typing.cast(typing.Any, _profile(columns)), held, seed)
    return {name: twinstore.column_cells(column) for name, column in drawn.items()}


def _of(columns: "dict[str, list[str]]", fever: bool) -> "list[float]":
    return sorted(float(cell) for cell, what in zip(columns["temperature"], columns["complaint"]) if (what == "fever") == fever)


def _with_age(columns: "dict[str, list[str]]", fever: bool) -> float:
    """The degrees a year of age adds, inside the visits for fever or inside the others."""
    pairs = [(float(age), float(warm)) for age, what, warm in zip(columns["age"], columns["complaint"], columns["temperature"])
             if (what == "fever") == fever]
    middle = [math.fsum(pair[at] for pair in pairs) / len(pairs) for at in (0, 1)]
    return (math.fsum((age - middle[0]) * (warm - middle[1]) for age, warm in pairs)
            / math.fsum((age - middle[0]) ** 2 for age, _warm in pairs))


@pytest.fixture(scope="module")
def visits() -> types.SimpleNamespace:
    columns = _visits(2.1)
    zone = _zone(columns)
    return types.SimpleNamespace(real=columns, zone=zone, twins=[_twin(zone, columns, seed) for seed in (0, 1, 2)])


def test_fever_keeps_its_temperatures(visits: types.SimpleNamespace) -> None:
    """Break: `_shaped` returning the drawn scores: the effect 0.15 short, the twentieth patient 0.6 degrees too cold."""
    real = (_of(visits.real, True), _of(visits.real, False))
    effect = math.fsum(real[0]) / len(real[0]) - math.fsum(real[1]) / len(real[1])
    for twin in visits.twins:
        assert sorted(twin["temperature"]) == sorted(visits.real["temperature"]), "every cell of the column stands"
        warm, other = _of(twin, True), _of(twin, False)
        assert abs(math.fsum(warm) / len(warm) - math.fsum(other) / len(other) - effect) <= 0.03
        for share in (0.05, 0.25, 0.5, 0.75, 0.95):
            assert abs(warm[int(share * len(warm))] - real[0][int(share * len(real[0]))]) <= 0.11, share
            assert abs(other[int(share * len(other))] - real[1][int(share * len(real[1]))]) <= 0.11, share


def test_what_else_moves_the_temperature_still_does(visits: types.SimpleNamespace) -> None:
    """Inside a complaint a year of age still adds its part. Break: the fit on the whole column's scores kept, the
    shapes alone put on: a third of it lost in fever."""
    for fever in (True, False):
        real = _with_age(visits.real, fever)
        added = [_with_age(twin, fever) for twin in visits.twins]
        assert abs(math.fsum(added) / len(added) - real) <= 0.15 * real, (fever, added, real)


def test_the_record_keeps_no_shape_of_few_rows_or_patients_nor_a_level_s_ends(visits: types.SimpleNamespace) -> None:
    shapes = _entry(visits.zone, "temperature")[R.SHAPES_KEY]
    levels = _entry(visits.zone, "complaint")["levels"]
    assert shapes["column"] == "complaint"
    held = {level: visits.real["complaint"].count(level) for level in COMPLAINTS}
    assert held["rare one"] < R.SHAPES_ROWS
    for code, level in enumerate(levels):
        # ...a level of few rows gives its mean and the common spread.
        assert len(shapes["points"][code]) == (R.SHAPES_POINTS if held[level] >= R.SHAPES_ROWS else 2), level
    # ...a hundred rows of one level in ten patients' hands, and in eleven: the owners are counted.
    codes = [1 if row < 200 else 0 for row in range(ROWS)]
    scores = [2.0 + row * 1e-4 if row < 200 else -0.02 for row in range(ROWS)]
    frames = {"label": R.Frame(R.LABEL, [], [], codes)}
    value = R.Target(R.NUMBER, scores, list(range(ROWS)), [], 0)
    for patients in (10, 11):
        owners = [row % patients if row < 200 else 1000 + row for row in range(ROWS)]
        found, _inside = R._shapes_of("label", 0.5, frames, value, owners)
        line = typing.cast("list[list[float]]", found["points"])[1]
        # ...ten patients give nothing of their own; of eleven the ends are the eleventh rows', no one patient's.
        assert line == [0.0, 1.0] if patients == 10 else (
            len(line) == R.SHAPES_POINTS and (line[0], line[-1]) == (round(scores[10], 6), round(scores[189], 6)))


def test_the_label_is_held_until_the_number_is_drawn(visits: types.SimpleNamespace) -> None:
    """The number is fitted inside the levels, so its model may read its label no more, and the draw still does; the same
    for a number of a cell of two (`120/80`). Break: `_last_reads` without `SHAPES_KEY`: the draw refuses the record."""
    label = {"name": "complaint", "kind": R.LABEL}
    number = {"name": "warm", "value": {"terms": [["one"]]}, R.SHAPES_KEY: {"column": "complaint", "points": []}}
    pair = {"name": "pressure", "kind": R.PAIR, R.PARTS_KEY: [number]}
    assert R._last_reads([label, number]) == {"complaint": 1}
    assert R._last_reads([label, {"name": "between"}, pair]) == {"complaint": 2}


def test_a_label_that_holds_little_of_the_spread_adds_nothing() -> None:
    """A quarter of a degree in fever: the plain model is right, and the record says nothing more."""
    assert R.SHAPES_KEY not in _entry(_zone(_visits(0.25)), "temperature")
