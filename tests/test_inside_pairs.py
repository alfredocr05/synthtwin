"""A cell that holds two numbers keeps its relations to the rest of the row in the twin (lane PAIRS, plans P4-D710 to P4-D713).

THE DEFECT (release 0.1.0, an invented table of a diabetes clinic's visits).
A blood pressure written `120/80` is one column holding two numbers. The
private record modelled columns of one number and columns of labels; this
column it kept, so its cells stood wherever the description's twin had put
them: the twin's systolic pressure rose by 0.14 mmHg for ten years of age
against a real 3.77, and a yes/no column written after the pressure had
nothing to do with it. Now each number of the cell is read as a number of its
own, and the twin deals whole cells. And a table of visits that held such a
column lost the course of EVERY number: the pressure read as a label moving
within patients made it a keyed table, whose courses the trajectories zone
leaves out (a sugar that falls by 13 a year fell by 0). Now each number is
moved, from where the relations put it, to the course the table has.

WHAT IS HELD HERE, each red on the break its case names:

* the shipped way, from the table to the twin: both numbers follow the
  patient's age and body mass, a later yes/no column and a later number
  follow both, a patient's readings stay alike;
* no reading is made: the column's cells are the description's twin's, cell
  for cell and count for count;
* the readings the role takes: three numbers, a number with a point, another
  mark, a blank cell, a word, one number alone; one row a patient; one
  reading a patient; six pressures of one row;
* a column of any other role is no pair, and a record without a pair draws
  the twin it drew;
* along the patient: the two numbers and the numbers beside them keep their
  course by arm, the row keeps its relations, and no label, blank or date
  leaves its row; a second unit, a mark of a high pressure and what hangs on
  that mark go with the number; a table without such a column, or whose value
  hangs on the name of a test, keeps the zone it had.

Every table is invented at run time by the standard library's `random`;
nothing is committed.
"""

from __future__ import annotations

import collections
import csv
import datetime
import io
import json
import math
import random
import types
import typing

import numpy
import pytest

import reliability_battery as B
import reliability_tables as T
from synthtwin import contract, generation, inside, inside_missing, inside_relations as R, inside_trajectories as C
from synthtwin import installation, parsing, twinstore

Table = typing.Dict[str, typing.List[str]]
SLASH = {"role": contract.ROLE_JOINED, "separator": "/", "n_parts": 2}


# -- the table, invented ----------------------------------------------------------------------------------------------


def _visits(persons: int, seed: int) -> Table:
    """Visits of patients of an age and a body mass on one of two arms: a sugar that falls along the visits on the first
    arm alone; a pressure that rises with age and body mass, is the patient's own by half and falls on the first arm
    too, its second number following the first and falling with age; then a kidney disease that follows the second
    number, and a score that follows both, one up, one down. One pressure in twenty-five is blank."""
    draw = random.Random(f"pairs-{seed}")
    out: Table = {name: [] for name in ("pid", "arm", "seen", "age", "mass", "sugar", "pressure", "kidney", "score")}
    for person in range(persons):
        age, mass, own, sweet = draw.gauss(61, 12), draw.gauss(31, 6), draw.gauss(0, 9), draw.gauss(0, 18)
        falls = draw.random() < 0.5
        day = float(datetime.date(2020, 1, 1).toordinal() + draw.randrange(900))
        first = day
        for _visit in range(draw.randint(2, 7)):
            years = (day - first) / 365.25 if falls else 0.0
            high = round(131 + 0.38 * (age - 61) + 0.45 * (mass - 31) + own - 5 * years + draw.gauss(0, 9))
            low = round(77 + 0.42 * (high - 131) - 0.22 * (age - 61) + draw.gauss(0, 6))
            out["pid"] += [f"{40_000_000 + 1_237 * person}"]
            out["arm"] += ["new" if falls else "usual"]
            out["seen"] += [datetime.date.fromordinal(int(day)).isoformat()]
            out["age"] += [f"{min(89, max(18, round(age)))}"]
            out["mass"] += [f"{mass:.1f}"]
            out["sugar"] += [f"{150 + sweet - 14 * years + draw.gauss(0, 11):.0f}"]
            out["pressure"] += ["" if draw.random() < 0.04 else f"{high}/{low}"]
            out["kidney"] += ["Y" if draw.random() < 1 / (1 + math.exp(1.2 - 0.09 * (low - 77))) else "N"]
            out["score"] += [f"{50 + 0.2 * (high - 131) - 0.3 * (low - 77) + draw.gauss(0, 3):.1f}"]
            day += draw.uniform(60, 190)
    return out


def _slopes(answer: "list[float]", *causes: "list[float]") -> "list[float]":
    design = numpy.column_stack([numpy.ones(len(answer)), *causes])
    return [float(each) for each in numpy.linalg.lstsq(design, numpy.array(answer), rcond=None)[0]][1:]


def _alike(first: "list[float]", second: "list[float]") -> float:
    return float(numpy.corrcoef(first, second)[0, 1])


def _a_year(table: Table, rows: "list[int]", values: "list[float]", arm: str = "new") -> float:
    """How much a number changes in a year within the patients of an arm: each patient's own line, pooled."""
    of: "dict[str, list[tuple[float, float]]]" = {}
    for row, value in zip(rows, values):
        if table["arm"][row] == arm:
            of.setdefault(table["pid"][row], []).append(
                (datetime.date.fromisoformat(table["seen"][row]).toordinal() / 365.25, value))
    above = below = 0.0
    for held in of.values():
        middle, mean = (sum(each[at] for each in held) / len(held) for at in (0, 1))
        above += sum((when - middle) * (value - mean) for when, value in held)
        below += sum((when - middle) ** 2 for when, _value in held)
    return above / below


def _judged(table: Table, column: str = "pressure", mark: str = "/") -> "dict[str, float]":
    """The table's own answers: what an analyst reads of the two numbers beside the other columns."""
    split = [cell.split(mark) if mark in cell else [] for cell in table[column]]
    rows = [row for row in range(len(split)) if split[row]]
    high, low = ([float(split[row][at]) for row in rows] for at in (0, 1))
    age, mass, score = ([float(table[name][row]) for row in rows] for name in ("age", "mass", "score"))
    kidney = [table["kidney"][row] == "Y" for row in rows]
    ill, well = ([value for value, held in zip(low, kidney) if held is each] for each in (True, False))
    by_age, by_mass = _slopes(high, age, mass)
    on_high, on_low = _slopes(score, high, low)
    place = {row: at for at, row in enumerate(rows)}
    pairs = [(place[row], place[row + 1]) for row in rows if row + 1 in place and table["pid"][row] == table["pid"][row + 1]]
    return {"first number, ten years of age": 10 * by_age, "first number, five of body mass": 5 * by_mass,
            "second number on the first, age held": _slopes(low, high, age)[0], "score on the first": on_high,
            "score on the second": on_low, "second number, kidney disease": sum(ill) / len(ill) - sum(well) / len(well),
            "first number, next visit": _alike([high[a] for a, _b in pairs], [high[b] for _a, b in pairs]),
            "first number a year, the new arm": _a_year(table, rows, high),
            "sugar a year, the new arm": _a_year(table, rows, [float(table["sugar"][row]) for row in rows])}


# How far a twin's answer may stand from the real one: about four spreads of a fresh table of this size.
REACH = {"first number, ten years of age": 1.0, "first number, five of body mass": 0.8,
         "second number on the first, age held": 0.05, "score on the first": 0.05, "score on the second": 0.06,
         "second number, kidney disease": 1.6, "first number, next visit": 0.12,
         "first number a year, the new arm": 2.4, "sugar a year, the new arm": 3.2}


# -- the shipped way ---------------------------------------------------------------------------------------------------


class Made(typing.NamedTuple):
    """A table through the shipped commands: the real cells, the twin's, the description's own twin's and the record."""

    real: Table
    twin: Table
    alone: Table
    zones: "dict[str, typing.Any]"


def _read(text: str) -> Table:
    rows = list(csv.reader(io.StringIO(text)))
    return {name: [row[at] for row in rows[1:]] for at, name in enumerate(rows[0])}


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Made:
    """1,100 patients of two to seven visits, described, its questions answered truthfully, and one twin written; beside
    it the twin of the description alone at the seed the record's twin starts from."""
    real = _visits(1100, 1)
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows([list(real), *zip(*real.values())])
    folder = tmp_path_factory.mktemp("pairs") / "product"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        # ...a table of 5,000 rows, its record written (the product keeps none under its floor of rows).
        patch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
        patch.setitem(T.FILES, "PAIRS", "visits.csv")
        patch.setitem(T.KNOWS, "PAIRS", {"pid": "identifier", "age": "years", "mass": "measurement", "arm": "keep",
                                         "sugar": "measurement", "pressure": "keep", "kidney": "keep",
                                         "score": "measurement"})
        patch.setitem(T.AGES, "PAIRS", ("age",))
        patch.setitem(T.PERSON, "PAIRS", "pid")
        product = B.make_twins(folder, "PAIRS", text.getvalue(), (0,), True)
    assert product.twins, product.errors
    records = sorted(places.private.glob(f"*{inside.SUFFIX}"))
    assert records, "no private record was written"
    described = contract.load_profile(f"{folder / 'out' / 'visits-profile.json'}")
    assert {column.name: column.role for column in described.columns}["pressure"] == contract.ROLE_JOINED
    first = int(numpy.random.default_rng(0).integers(0, 2 ** 64 - 1, size=2, dtype="uint64", endpoint=True)[0])
    held = generation.generate_held(described, first).held_columns
    assert held is not None
    alone = {column.name: twinstore.column_cells(held[at]) for at, column in enumerate(described.columns)}
    return Made(real, _read(product.twins[0]), alone,
                typing.cast("dict[str, typing.Any]", inside.load_record(records[-1])["zones"]))


@pytest.mark.parametrize("answer", list(REACH))
def test_the_two_numbers_keep_their_relations_the_shipped_way(made: Made, answer: str) -> None:
    # Break: `inside_relations.PAIRS_MODELLED` off, as release 0.1.0: the column kept, its cells where they stood; for
    # the two changes a year, `inside_trajectories.COURSES_LAID` off: the table a keyed one, no number on its course.
    real, twin = _judged(made.real)[answer], _judged(made.twin)[answer]
    assert abs(twin - real) <= REACH[answer], (answer, real, twin)


def test_no_reading_is_made(made: Made) -> None:
    # Break: `redeal_pair` writing a row's two numbers from two cells.
    assert collections.Counter(made.twin["pressure"]) == collections.Counter(made.alone["pressure"])


# -- the zone alone, on small tables fitted and drawn in memory ---------------------------------------------------------


def _zone(table: Table, kinds: "dict[str, str]", blocks: "dict[str, dict[str, object]]", person: str = "") -> "dict[str, typing.Any]":
    """The relations zone of a table: its numbers and labels by ``kinds``, its joined numbers by their description's
    ``blocks``, every other column kept."""
    rows = len(next(iter(table.values())))
    persons = R.persons_of(table[person]) if person else None
    sample = R.sample_rows(rows, persons=persons)
    encoded: "list[R.Encoded]" = []
    for place, name in enumerate(table):
        kind = kinds.get(name, "")
        why = "" if kind else (R.NAMES_THE_PERSON if name == person else R.KEPT_AS_JOINED)
        spec = R.ColumnSpec(name, place, kind, 0, tuple(sorted(set(table[name]))) if kind == R.LABEL else (), why)
        found = R.encode(spec, table[name], sample, persons)
        encoded += [found] if found is not None else R.encode_pair(spec, blocks.get(name, {}), table[name], sample, persons)
    owners = [persons.person[row] for row in sample] if persons is not None else None
    return R.fit_zone(encoded, len(sample), rows, owners, person)


def _twin(zone: "dict[str, typing.Any]", strict: Table, seed: int = 7) -> Table:
    """The zone's twin, written with ``strict``'s cells (the description's twin's, here the real ones dealt at random)."""
    profile = typing.cast(contract.Profile, types.SimpleNamespace(
        n_rows=zone["rows"], columns=[types.SimpleNamespace(name=name) for name in strict]))
    held = {name: twinstore.held_column(cells) for name, cells in strict.items()}
    drawn = R.draw_columns(zone, profile, held, seed)
    return {name: twinstore.column_cells(drawn[name]) if name in drawn else strict[name] for name in strict}


def _shuffled(table: Table, *columns: str) -> Table:
    draw = random.Random("dealt at random")
    return {name: draw.sample(cells, len(cells)) if name in columns else cells for name, cells in table.items()}


def _part(table: Table, column: str, mark: str, at: int) -> "tuple[list[float], list[int]]":
    """One number of a column's cells, and the rows that hold it."""
    rows = [row for row, cell in enumerate(table[column]) if mark in cell]
    return [float(table[column][row].split(mark)[at]) for row in rows], rows


READINGS = {
    "a slash": ("/", ("{:.0f}", "{:.0f}")), "a colon": (":", ("{:.0f}", "{:02.0f}")),
    "a point in one number": ("/", ("{:.1f}", "{:.0f}")), "a mark between blanks": (" x ", ("{:.1f}", "{:.1f}")),
    "three numbers": ("/", ("{:.0f}", "{:.0f}", "{:.0f}")),
}


@pytest.mark.parametrize("reading", list(READINGS))
def test_each_number_of_a_cell_follows_the_row_whatever_stands_between_them(reading: str) -> None:
    """One row a patient. Breaks: `cells_matched` ordering every band by the first number; a third number not matched."""
    mark, forms = READINGS[reading]
    draw = random.Random(f"readings-{reading}")
    table: Table = {"x": [], "cell": [], "after": []}
    slopes = (6.0, -5.0, 4.0)
    for _row in range(3000):
        x = draw.gauss(0, 1)
        first = 60 + slopes[0] * x + draw.gauss(0, 6)
        values = [first] + [40 + 0.4 * (first - 60) + slope * x + draw.gauss(0, 4) for slope in slopes[1:len(forms)]]
        table["x"] += [f"{x:.3f}"]
        table["cell"] += [mark.join(form.format(max(1.0, value)) for form, value in zip(forms, values))]
        table["after"] += [f"{0.5 * (values[-1] - 40) + draw.gauss(0, 2):.2f}"]
    block = {"role": contract.ROLE_JOINED, "separator": mark, "n_parts": len(forms)}
    zone = _zone(table, {"x": R.NUMBER, "after": R.NUMBER}, {"cell": block})
    strict = _shuffled(table, "cell", "after")
    twin = _twin(zone, strict)
    assert collections.Counter(twin["cell"]) == collections.Counter(strict["cell"])
    for at in range(len(forms)):
        for other in ("x", "after"):
            real, drawn = (_alike(_part(each, "cell", mark, at)[0], [float(cell) for cell in each[other]])
                           for each in (table, twin))
            assert abs(drawn - real) <= 0.06, (at, other, real, drawn)


def test_a_blank_a_word_and_a_number_alone_keep_their_counts_and_blanks_their_rows() -> None:
    """Breaks: a number alone read as the pair's first; a later number offering its own empty state to the next fits."""
    draw = random.Random("states")
    table: Table = {"x": [], "cell": [], "after": []}
    for _row in range(4000):
        x = draw.gauss(0, 1)
        high, low = 120 + 10 * x + draw.gauss(0, 8), 75 + draw.gauss(0, 6)
        blank = draw.random() < 1 / (1 + math.exp(2.5 - 1.2 * x))
        cell = "" if blank else draw.choice(("refused", f"{high:.0f}")) if draw.random() < 0.02 else f"{high:.0f}/{low:.0f}"
        table["x"] += [f"{x:.3f}"]
        table["cell"] += [cell]
        table["after"] += [f"{(3.0 if blank else 0.0) + 0.1 * (0.0 if blank else low - 75) + draw.gauss(0, 1):.2f}"]
    zone = _zone(table, {"x": R.NUMBER, "after": R.NUMBER}, {"cell": SLASH})
    first, second = R.parts_of(next(entry for entry in zone["columns"] if entry["name"] == "cell"))
    words = sum(bool(cell) and "/" not in cell for cell in table["cell"])
    assert first["states"][R.WORD] == second["states"][R.WORD] == words > 0
    assert second["presence"] is None
    after = next(entry for entry in zone["columns"] if entry["name"] == "after")
    assert ["state", first["name"], R.EMPTY] in after["value"]["terms"]
    assert not [term for term in after["value"]["terms"] if term[:2] == ["state", second["name"]]]
    strict = _shuffled(table, "cell", "after")
    twin = _twin(zone, strict)
    assert collections.Counter(twin["cell"]) == collections.Counter(strict["cell"])
    for each in (table, twin):
        blanks = [not cell for cell in each["cell"]]
        apart = [sum(float(value) for value, held in zip(each[name], blanks) if held is side) / blanks.count(side)
                 for name in ("x", "after") for side in (True, False)]
        assert apart[0] - apart[1] > 0.7 and 2.7 < apart[2] - apart[3] < 3.3, apart


def _once(persons: int) -> Table:
    """A pressure read once a patient and written on each of its visits, beside a weight that follows it."""
    draw = random.Random("once a patient")
    table: Table = {name: [] for name in ("pid", "age", "pressure", "weight")}
    for person in range(persons):
        age = draw.gauss(60, 10)
        high = 130 + 0.8 * (age - 60) + draw.gauss(0, 8)
        low = 78 + 0.4 * (high - 130) - 0.4 * (age - 60) + draw.gauss(0, 5)
        for _visit in range(draw.randint(1, 5)):
            table["pid"] += [f"P{10_000 + person}"]
            table["age"] += [f"{age:.0f}"]
            table["pressure"] += [f"{high:.0f}/{low:.0f}"]
            table["weight"] += [f"{80 - 0.5 * (low - 78) + draw.gauss(0, 4):.1f}"]
    return table


def test_a_reading_held_once_a_patient_stays_one_a_patient() -> None:
    """Break: `encode_pair` taking each number's own level, or dealing the cells a row at a time."""
    table = _once(1500)
    zone = _zone(table, {"age": R.NUMBER, "weight": R.NUMBER}, {"pressure": SLASH}, "pid")
    entry = next(each for each in zone["columns"] if each["name"] == "pressure")
    assert entry["level"] == R.PATIENT and [part["level"] for part in entry["parts"]] == [R.PATIENT, R.PATIENT]
    assert inside_missing.once_of(zone) == {"age", *R.frame_names_of(entry)}
    strict = _shuffled(table, "weight")
    held = {pid: cell for pid, cell in zip(table["pid"], table["pressure"])}
    dealt = dict(zip(held, random.Random("persons").sample(list(held.values()), len(held))))
    strict["pressure"] = [dealt[pid] for pid in table["pid"]]
    twin = _twin(zone, strict)
    assert len(set(zip(twin["pid"], twin["pressure"]))) == len(held)
    assert set(twin["pressure"]) <= set(strict["pressure"])
    for at in range(2):
        for name in ("age", "weight"):
            real, drawn = (_alike(_part(each, "pressure", "/", at)[0], [float(cell) for cell in each[name]])
                           for each in (table, twin))
            assert abs(drawn - real) <= 0.09, (at, name, real, drawn)


def test_the_pressures_of_one_row_follow_each_other() -> None:
    """Six pressures of one operation, each following the one before. Break: a pair not read by the columns after it."""
    draw = random.Random("six")
    names = [f"pressure_{minute}" for minute in range(0, 30, 5)]
    table: Table = {name: [] for name in names}
    for _row in range(2500):
        high, low = draw.gauss(125, 15), draw.gauss(75, 9)
        for name in names:
            table[name] += [f"{high:.0f}/{low:.0f}"]
            high, low = 125 + 0.85 * (high - 125) + draw.gauss(0, 8), 75 + 0.8 * (low - 75) + draw.gauss(0, 5.4)
    twin = _twin(_zone(table, {}, {name: SLASH for name in names}), _shuffled(table, *names))
    for at in range(2):
        for first, second in ((0, 1), (4, 5), (0, 5)):
            real, drawn = (_alike(*(_part(each, names[name], "/", at)[0] for name in (first, second)))
                           for each in (table, twin))
            assert abs(drawn - real) <= 0.08, (at, first, second, real, drawn)


def test_a_place_that_never_varies_goes_with_its_cell() -> None:
    draw = random.Random("sight")
    lines = ("20", "25", "30", "40", "50", "70", "100", "200")
    table: Table = {"x": [], "sight": []}
    for _row in range(2000):
        x = draw.gauss(0, 1)
        table["x"] += [f"{x:.3f}"]
        table["sight"] += ["20/" + lines[min(7, max(0, round(3.5 + 1.5 * x + draw.gauss(0, 1))))]]
    zone = _zone(table, {"x": R.NUMBER}, {"sight": SLASH})
    entry = next(each for each in zone["columns"] if each["name"] == "sight")
    assert [part[R.PART_KEY]["at"] for part in entry["parts"]] == [1]
    twin = _twin(zone, _shuffled(table, "sight"))
    real, drawn = (_alike(_part(each, "sight", "/", 1)[0], [float(cell) for cell in each["x"]]) for each in (table, twin))
    assert abs(drawn - real) <= 0.06, (real, drawn)


def test_a_column_of_another_role_is_no_pair_and_moves_nothing() -> None:
    """A long table's value column holding `120/80` for one test and `98.6` for another is no column of joined numbers."""
    draw = random.Random("long")
    cells = [f"{draw.gauss(120, 15):.0f}/{draw.gauss(75, 9):.0f}" for _row in range(400)]
    for role in (contract.ROLE_TEXT, contract.ROLE_LONG_TAIL, contract.ROLE_CATEGORICAL, contract.ROLE_IDENTIFIER):
        block = {**SLASH, "role": role, "name": "value"}
        spec = R.column_spec(block, 0, ())
        assert R.encode_pair(spec, block, cells, list(range(400))) == [], role
    joined = {**SLASH, "name": "value"}
    assert len(R.encode_pair(R.column_spec(joined, 0, ()), joined, cells, list(range(400)))) == 2
    # ...nor one that names the person, carries a key or is an age's.
    assert R.encode_pair(R.column_spec(joined, 0, ("value",)), joined, cells, list(range(400))) == []
    for more in ({"keyed_by": "test"}, {"top_coded": 90}, {"structural_role": "identifier"}):
        block = {**joined, **more}
        assert R.encode_pair(R.column_spec(block, 0, ()), block, cells, list(range(400))) == [], more


def test_a_table_without_such_a_column_keeps_its_record_and_its_twin(monkeypatch: pytest.MonkeyPatch) -> None:
    table = _once(300)
    del table["pressure"]
    made: "list[tuple[str, Table]]" = []
    for switch in (True, False):
        monkeypatch.setattr(R, "PAIRS_MODELLED", switch)
        zone = _zone(table, {"age": R.NUMBER, "weight": R.NUMBER}, {}, "pid")
        made += [(json.dumps(zone, sort_keys=True), _twin(zone, _shuffled(table, "weight")))]
    assert made[0] == made[1]


def test_every_cell_is_dealt_once_and_to_its_own_band() -> None:
    draw = random.Random("bands")
    rows = 2000
    ranks = [draw.sample(range(rows), rows) for _part in range(2)]
    spots = [[float(draw.randint(0, 60)) for _row in range(rows)] for _part in range(2)]
    given: "dict[int, int]" = {}
    R.cells_matched(list(range(rows)), None, list(range(rows)), ranks, spots, 0, 5, given)
    assert sorted(given.values()) == list(range(rows))
    ordered = sorted(spots[0])
    # ...no row further from the number its own rank asks than a band and the ties at its ends reach.
    least = R._band_least(rows, 2)
    tie = max(collections.Counter(spots[0]).values())
    for row in range(rows):
        low, high = (ordered[min(rows - 1, max(0, ranks[0][row] + side * (2 * least + tie)))] for side in (-1, 1))
        assert low <= spots[0][given[row]] <= high


# -- along the patient ---------------------------------------------------------------------------------------------------


def _holds(name: str = "pressure", mark: str = "/", count: int = 2) -> "dict[str, object]":
    """What a record's relations zone says of a column it holds as joined numbers, as far as the courses read it."""
    return {R.ZONE: {"columns": [{"name": name, "kind": R.PAIR, "separator": mark, "of": count}]}}


def _courses(table: Table) -> "dict[str, typing.Any]":
    """The trajectories zone of a table as a record keeps it that holds its pressures as joined numbers."""
    read = C.zone_from_columns(table, "pid")
    assert read is not None
    return C.zone_by_role(read, _holds())


def _laid(zone: "dict[str, typing.Any]", twin: Table, **more: typing.Any) -> Table:
    """A twin's cells once the zone's courses are laid on them, its rows and its dates where they stand."""
    got = C.applied(zone, list(twin), {name: list(cells) for name, cells in twin.items()}, 5, timing=False, **more)
    assert set(got.columns) == set(twin)
    for name in twin:
        assert collections.Counter(got.columns[name]) == collections.Counter(twin[name]), name
    return got.columns


def _numbers_of(zone: "dict[str, typing.Any]") -> "list[str]":
    return [entry["column"] for entry in zone[C.LAID]["numbers"]]


PARTS = [R.part_name("pressure", at) for at in range(2)]


def test_a_record_lays_the_courses_only_where_it_holds_joined_numbers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Break: `zone_by_role` keeping the courses whatever the relations zone says."""
    table = _visits(260, 3)
    read = C.zone_from_columns(table, "pid")
    monkeypatch.setattr(C, "COURSES_LAID", False)
    before = C.zone_from_columns(table, "pid")
    assert read is not None and before is not None and before["keyed"] is True and before["numbers"] == []
    assert sorted(_numbers_of(C.zone_by_role(read, _holds()))) == sorted([*PARTS, "sugar", "score"])
    # ...the zone it always had where the column is a code, a label, or split another way.
    for held in ({}, {R.ZONE: {"columns": [{"name": "pressure", "kind": R.LABEL}]}}, _holds(count=3), _holds(mark="-"),
                 _holds(name="other")):
        assert C.zone_by_role(read, held) == before, held


def test_each_number_is_moved_to_its_course_and_the_row_keeps_its_relations() -> None:
    """The relations drawn, then the courses laid. Breaks: the numbers of a cell dealt each by itself; the change's own
    lean on the patient's columns left in (`_laid_change`)."""
    table = _visits(900, 20)
    relations = _zone(table, {"arm": R.LABEL, "age": R.NUMBER, "mass": R.NUMBER, "sugar": R.NUMBER, "kidney": R.LABEL,
                              "score": R.NUMBER}, {"pressure": SLASH}, "pid")
    drawn = _twin(relations, _shuffled(table, "sugar", "pressure", "kidney", "score"))
    twin = _laid(C.zone_by_role(typing.cast("dict[str, object]", C.zone_from_columns(table, "pid")), {R.ZONE: relations}), drawn)
    for name in ("pid", "arm", "seen", "age", "mass", "kidney"):
        assert twin[name] == drawn[name], name
    assert [not cell for cell in twin["pressure"]] == [not cell for cell in drawn["pressure"]]
    real, stood, laid = _judged(table), _judged(drawn), _judged(twin)
    for answer in REACH:
        if answer.endswith("a year, the new arm"):
            assert abs(stood[answer]) < 1.5 and abs(laid[answer] - real[answer]) <= REACH[answer], (answer, real, laid)
        elif answer != "first number, next visit":
            assert abs(laid[answer] - stood[answer]) <= REACH[answer] / 4, (answer, stood, laid)
    assert abs(laid["first number, next visit"] - real["first number, next visit"]) <= 0.06


def test_the_table_itself_keeps_every_number() -> None:
    """What the twin already holds is left alone. Break: `_laid_places` ordering by the row where two scores are one."""
    table = _visits(400, 4)
    twin = _laid(_courses(table), table)
    assert twin["sugar"] == table["sugar"] and twin["score"] == table["score"]
    for at in range(2):
        moved = [abs(one - other) for one, other in zip(*(_part(each, "pressure", "/", at)[0] for each in (table, twin)))]
        assert sum(moved) / len(moved) < 1.5, at


PILLS = ("amlodipine", "lisinopril", "losartan")


def _marked(persons: int, seed: int, dated: bool = False) -> Table:
    """Visits whose high pressures are marked: there alone a pill is named (for two of the three with its tablets), the
    pressure read again, marked again, and a clinic named where it is high still (and if ``dated`` a day the pills began);
    a mean pressure; a sugar in two units; both falling on the new arm, the sugar with an insulin once begun too; a ward
    and its code."""
    draw = random.Random(f"marked-{seed}")
    out: Table = {name: [] for name in ("pid", "arm", "seen", "sugar", "mmol", "pressure", "mean", "high", "pill", "tablets",
                                        "again", "still", "clinic", "ward", "ward_code", "insulin", *(("since",) if dated else ()))}
    for person in range(persons):
        new, own, sweet = draw.random() < 0.5, draw.gauss(0, 10), draw.gauss(0, 20)
        first = day = datetime.date(2020, 1, 1).toordinal() + draw.randrange(900)
        begins = draw.randrange(1, 9) if draw.random() < 0.4 + 0.012 * sweet else 99
        for visit in range(draw.randint(2, 7)):
            years = (day - first) / 365.25 if new else 0.0
            high = round(134 + own - 8 * years + draw.gauss(0, 9))
            low = round(80 + 0.4 * (high - 134) + draw.gauss(0, 6))
            again = (round(high - 3 + draw.gauss(0, 6)), round(low - 2 + draw.gauss(0, 4)))
            sugar = round(150 + sweet - 14 * years - (25 if visit >= begins else 0) + draw.gauss(0, 9))
            mark, still, ward = _is_high(high, low), _is_high(*again), draw.choice("ABCD")
            pill = draw.choice(PILLS) if mark else ""
            row = [f"{70_000 + person}", "new" if new else "usual", f"{datetime.date.fromordinal(day)}", f"{sugar}",
                   f"{sugar / 18:.1f}", f"{high}/{low}", f"{(high + 2 * low) / 3:.0f}", "Y" if mark else "N", pill,
                   f"{draw.randint(1, 4)}" if pill in PILLS[:2] else "", f"{again[0]}/{again[1]}" if mark else "",
                   ("Y" if still else "N") if mark else "", draw.choice(("kidney", "heart", "home")) if mark and still else "",
                   f"ward {ward}", f"{100 + 7 * ord(ward)}", "Y" if visit >= begins else "N"]
            row += [f"{datetime.date.fromordinal(day - draw.randrange(900))}" if mark else ""] if dated else []
            for name, cell in zip(out, row):
                out[name] += [cell]
            day += draw.randint(60, 190)
    return out


def _is_high(high: int, low: int) -> bool:
    return high >= 140 or low >= 90


def _courses_of_marked(table: Table) -> "dict[str, typing.Any]":
    """The zone of a table of `_marked`, as a record keeps it that holds both its pressures as joined numbers."""
    read = C.zone_from_columns(table, "pid")
    assert read is not None
    return C.zone_by_role(read, {R.ZONE: {"columns": [{"name": name, "kind": R.PAIR, "separator": "/", "of": 2}
                                                      for name in ("pressure", "again")]}})


def _own_rows_dealt(table: Table, stay: "tuple[str, ...]") -> Table:
    """The table with every patient's visits dealt over its own dates, the columns ``stay`` names on their rows: each
    relation of a row and of a patient stands, every course is gone."""
    draw = random.Random("own rows")
    of: "dict[str, list[int]]" = {}
    for row, person in enumerate(table["pid"]):
        of.setdefault(person, []).append(row)
    out = {name: list(cells) for name, cells in table.items()}
    for rows in of.values():
        for taker, source in zip(rows, draw.sample(rows, len(rows))):
            for name in out:
                if name not in stay:
                    out[name][taker] = table[name][source]
    return out


def _broken(table: Table) -> "dict[str, int]":
    """How many rows break each rule `_marked` was made by."""
    first, again = ([[int(value) for value in cell.split("/")] if cell else [] for cell in table[name]]
                    for name in ("pressure", "again"))
    marks, stills = table["high"], table["still"]
    out = {"a high pressure is marked": sum(_is_high(*each) is not (mark == "Y") for each, mark in zip(first, marks)),
           "its mean": sum(f"{(high + 2 * low) / 3:.0f}" != mean for (high, low), mean in zip(first, table["mean"])),
           "a pill where it is marked": sum(bool(pill) is not (mark == "Y") for pill, mark in zip(table["pill"], marks)),
           "tablets for two pills": sum(bool(cell) is not (pill in PILLS[:2]) for cell, pill in zip(table["tablets"], table["pill"])),
           "read again where it is marked": sum(bool(each) is not (mark == "Y") for each, mark in zip(again, marks)),
           "marked again": sum(still != (("Y" if _is_high(*each) else "N") if each else "") for each, still in zip(again, stills)),
           "a clinic where it is high still": sum(bool(cell) is not (still == "Y") for cell, still in zip(table["clinic"], stills)),
           "one sugar in two units": sum(f"{int(one) / 18:.1f}" != other for one, other in zip(table["sugar"], table["mmol"])),
           "a ward's code": len(set(zip(table["ward"], table["ward_code"]))) - 4}
    if "since" in table:
        out["a day where it is marked"] = sum(bool(day) is not (mark == "Y") for day, mark in zip(table["since"], marks))
    return out


@pytest.mark.parametrize("dated", (False, True))
def test_what_a_number_says_goes_with_it_and_what_hangs_on_that_too(dated: bool) -> None:
    """Breaks: `_gone_along` off (a pill named where no pressure is high); the blank cells beside a mark not told apart
    (`_blank_alike`: a day of beginning on a row no longer marked); the second mark laid before the first; a second unit
    laid by itself."""
    table = _marked(700, 1, dated)
    zone = _courses_of_marked(table)
    assert sorted(_numbers_of(zone)) == sorted([*PARTS, "sugar", "tablets", *(R.part_name("again", at) for at in range(2))])
    beside = {leader: set(others) for leader, others in zone[C.LAID]["beside"]}
    assert beside == {"pressure": {"mean", "high"}, "again": {"still"}, "sugar": {"mmol"}}
    standing = _own_rows_dealt(table, ("pid", "arm", "seen", "ward", "ward_code", "insulin"))
    twin = _laid(zone, standing)
    assert set(_broken(table).values()) == set(_broken(twin).values()) == {0}, _broken(twin)
    for name in ("pid", "arm", "seen", "ward", "ward_code", "insulin", *(("since",) if dated else ())):
        assert twin[name] == standing[name], name
    rows = list(range(len(table["pid"])))
    for name, reach in (("pressure", 2.4), ("sugar", 3.2)):
        real, stood, laid = (_a_year(each, rows, [float(cell.split("/")[0]) for cell in each[name]])
                             for each in (table, standing, twin))
        assert abs(stood) < 2.5 and abs(laid - real) <= reach, (name, real, stood, laid)
    # ...and a medicine once begun lowers the sugar of the patient who begins it.
    begun = {"real": _marked(700, 1), "twin": twin}
    falls = {each: _when_begun(begun[each]) for each in begun}
    assert abs(_when_begun(standing)) < 5 and falls["twin"] < -18, falls


def _when_begun(table: Table) -> float:
    """How far a patient's sugar on insulin stands from its own without, the change a year of the new arm taken off."""
    of: "dict[str, list[tuple[float, float, float]]]" = {}
    for row, person in enumerate(table["pid"]):
        years = datetime.date.fromisoformat(table["seen"][row]).toordinal() / 365.25 if table["arm"][row] == "new" else 0.0
        of.setdefault(person, []).append((years, float(table["insulin"][row] == "Y"), float(table["sugar"][row])))
    centred: "list[list[float]]" = [[], [], []]
    for held in of.values():
        for at in range(3):
            mean = sum(each[at] for each in held) / len(held)
            centred[at] += [each[at] - mean for each in held]
    return _slopes(centred[2], centred[0], centred[1])[1]


def test_the_same_visits_dated_month_first_give_the_same_twin() -> None:
    """A date written 12/24/2019 is a label of many levels to the zone's own reading. Break: `_any_moment` reading the
    zone's dates alone."""
    table = _visits(300, 7)
    first = {**table, "seen": [f"{int(cell[5:7])}/{int(cell[8:])}/{cell[:4]}" for cell in table["seen"]]}
    zones = [_courses(each) for each in (table, first)]
    assert zones[1]["order"]["anchor"] == "" and [zone[C.LAID]["dated"] for zone in zones] == ["seen", "seen"]
    standing = _own_rows_dealt(table, ("pid", "arm", "seen", "age", "mass"))
    twins = [_laid(zone, {**standing, "seen": each["seen"]}) for zone, each in zip(zones, (table, first))]
    assert twins[0]["sugar"] != standing["sugar"]
    assert all(twins[0][name] == twins[1][name] for name in table if name != "seen")


def test_a_column_that_must_stay_keeps_the_number_it_goes_with() -> None:
    """Break: `_courses_laid` reading what must stay for the number's own column alone."""
    table = _marked(400, 2)
    standing = _own_rows_dealt(table, ("pid", "arm", "seen", "ward", "ward_code", "insulin"))
    twin = _laid(_courses_of_marked(table), standing, kept=("mmol",))
    assert twin["mmol"] == standing["mmol"] and twin["sugar"] == standing["sugar"]
    assert twin["pressure"] != standing["pressure"] and set(_broken(twin).values()) == {0}


def test_courses_that_cannot_be_read_or_laid_leave_the_rest_as_it_was(monkeypatch: pytest.MonkeyPatch) -> None:
    """Break: the error let through, and with it the whole zone lost."""
    table = _visits(260, 8)
    zone = _courses(table)
    before = {name: cells for name, cells in typing.cast("dict[str, object]", C.zone_from_columns(table, "pid")).items()
              if name != C.LAID}

    def broken(*_given: object) -> object:
        raise ValueError("an invented failure")

    monkeypatch.setattr(C, "_laid_fits", broken)
    assert _laid(zone, table) == table
    assert C.zone_from_columns(table, "pid") == before


def test_a_value_that_hangs_on_the_name_of_a_test_is_no_course_of_the_table() -> None:
    """Break: `_typed` finding nothing."""
    draw = random.Random("a long table")
    of = {"platelets": (250.0, 60.0, "k/uL"), "potassium": (4.1, 0.4, "mmol/L"), "sodium": (140.0, 3.0, "mEq/L")}
    table = _visits(300, 6)
    table["test"] = [draw.choice(sorted(of)) for _cell in table["pid"]]
    table["unit"] = [of[test][2] for test in table["test"]]
    table["value"] = [f"{draw.gauss(*of[test][:2]):.1f}" for test in table["test"]]
    # ...one value beside three numbers that say the same of every row: a table of visits, the value left as it stands.
    assert sorted(_numbers_of(_courses(table))) == sorted([*PARTS, "sugar", "score"])
    # ...and a table of tests, a pressure on each of its rows: the zone it had, a course for each test.
    long = {name: table[name] for name in table if name not in ("sugar", "score")}
    zone = _courses(long)
    assert C.LAID not in zone and zone["key"] == "test" and {entry["level"] for entry in zone["keys"]} == set(of)


def test_a_table_without_such_a_column_keeps_its_zone(monkeypatch: pytest.MonkeyPatch) -> None:
    draw = random.Random("no pair")
    table = _visits(200, 5)
    del table["pressure"]
    wards = {**table, "ward": [draw.choice(("a", "b", "c")) for _cell in table["pid"]]}
    clocks = {**table, "taken": [f"{draw.randrange(24):02d}:{draw.randrange(60):02d}" for _cell in table["pid"]]}
    made: "list[list[str]]" = []
    for switch in (True, False):
        monkeypatch.setattr(C, "COURSES_LAID", switch)
        made += [[json.dumps(C.zone_from_columns(each, "pid"), sort_keys=True) for each in (table, wards, clocks)]]
    assert made[0] == made[1]


def test_which_cells_read_as_numbers_joined() -> None:
    """Dates, times of day and labels are none."""
    draw = random.Random("forms")
    days = [datetime.date(2020, 1, 1) + datetime.timedelta(days=draw.randrange(2000)) for _row in range(500)]
    clocks = [f"{draw.randrange(24):02d}:{draw.randrange(60):02d}" for _row in range(500)]
    for cells in ([day.isoformat() for day in days], [f"{day.month}/{day.day}/{day.year}" for day in days], clocks,
                  [f"{value}" for value in range(500)], ["ward a", "ward b", "ward c"] * 100, ["", " "] * 40):
        assert C._joined_form(cells) is None, cells[0]
    assert C._joined_form([f"{draw.randrange(48)}:{draw.randrange(60):02d}" for _row in range(500)]) == (":", 2)
    assert C._joined_form([f"{draw.gauss(37, 1):.1f} / {draw.randrange(90)}" for _row in range(500)] + ["refused"] * 40) == (" / ", 2)
    assert C._joined_form(["120/80"] * 80 + ["refused"] * 20) is None


def test_which_labels_a_number_says() -> None:
    """A class of a pressure by both its numbers, never a doctor's word that goes with it more often than not. Break: `_told`
    cutting by the first number alone."""
    draw = random.Random("classes")
    high = [draw.gauss(130, 16) for _row in range(3000)]
    low = [80 + 0.4 * (each - 130) + draw.gauss(0, 7) for each in high]
    numbers: "list[list[float | None]]" = [[round(value) for value in values] for values in (high, low)]
    read = [(round(one), round(other)) for one, other in zip(high, low)]
    stage = ["2" if one >= 140 or other >= 90 else "1" if one >= 130 or other >= 80 else "elevated" if one >= 120 else "normal"
             for one, other in read]
    said = [("Y" if one >= 140 else "N") if draw.random() < 0.8 else draw.choice("YN") for one, _other in read]
    assert C._told(numbers, stage) and not C._told(numbers, said)
    assert not C._told(numbers, [f"{row % 13}" for row in range(3000)]) and not C._told(numbers, ["Y"] * 3000)
    columns: "list[list[float | None]]" = [[*values] for values in (high, [round(2.20462 * value, 1) for value in high], low, [
        round((one + 2 * other) / 3) for one, other in zip(high, low)])]
    first, pounds, second, mean = columns
    assert C._in_line([first], pounds) and not C._in_line([first], second)
    assert C._in_line([first, second], mean) and not C._in_line([first], mean)


@pytest.mark.parametrize(("rows", "marked"), [(8, 3), (60, 5)])
def test_a_few_rows_say_no_label(rows: int, marked: int) -> None:
    """A mark on a few rows that has nothing to do with a number does not go with it, and one of its highest values does
    from 50 rows on. Break: `_told` without its least rows, or without the rows each cut must set right (38 of the first 40
    draws are told by chance, and 10 of the second)."""
    chance = own = 0
    for seed in range(40):
        draw = random.Random(f"few {seed}")
        values: "list[float | None]" = [draw.gauss(0, 1) for _row in range(rows)]
        some = draw.sample(range(rows), marked)
        chance += C._told([values], ["Y" if row in some else "N" for row in range(rows)])
        end = sorted(value for value in values if value is not None)[-marked]
        own += C._told([values], ["Y" if value is not None and value >= end else "N" for value in values])
    assert (chance, own) == (0, 40 if rows >= 50 else 0)


FOLLOWING = {"mass": {"weight"}, "filtration": {"creatinine"}, "ratio": {"fat", "good"}, "per_kilogram": {"weight"},
             "quotient": {R.part_name("pressure", 0), R.part_name("pressure", 1)}}


def _filtration(creatinine: float, age: int, who: str) -> float:
    """A filtration rate by creatinine, age and who it is of: a curve with a bend."""
    turn, below = (0.7, -0.241) if who == "woman" else (0.9, -0.302)
    return (142.0 * min(creatinine / turn, 1.0) ** below * max(creatinine / turn, 1.0) ** -1.2 * 0.9938 ** age
            * (1.012 if who == "woman" else 1.0))


def _worked_out(persons: int) -> Table:
    """Invented visits with a pressure `120/80` and numbers worked out from others of the row (`FOLLOWING`). In the new arm
    the weight, the pressure and the fat fall and the creatinine rises. The sugar only goes with the weight."""
    draw = random.Random("worked out")
    names = ("person", "arm", "who", "age", "tall", "seen", "pressure", "quotient", "weight", "mass", "creatinine",
             "filtration", "fat", "good", "ratio", "sugar", "amount", "per_kilogram")
    table: Table = {name: [] for name in names}
    for person in range(persons):
        arm, who, age = draw.choice(("new", "usual")), draw.choice(("woman", "man")), draw.randint(35, 80)
        tall = round(draw.gauss(163 if who == "woman" else 176, 7))
        own, mass, kidney = draw.gauss(0, 10), max(18.0, draw.gauss(31, 5)), draw.gauss(0, 0.32)
        fat, good, sweet, amount = draw.gauss(195, 28), draw.gauss(52, 10), draw.gauss(0, 12), draw.choice((500, 750, 1000))
        first = day = datetime.date(2020, 1, 1).toordinal() + draw.randrange(900)
        for _visit in range(draw.randint(3, 7)):
            years = (day - first) / 365.25 if arm == "new" else 0.0
            high = round(134 + own - 8 * years + draw.gauss(0, 9))
            low = round(80 + 0.4 * (high - 134) + draw.gauss(0, 6))
            weight = round(max(35.0, mass * (tall / 100) ** 2 - 11 * years + draw.gauss(0, 1.3)), 1)
            creatinine = round((1.2 if who == "man" else 1.0) * math.exp(0.004 * (age - 60) + kidney + 0.35 * years + draw.gauss(0, 0.1)), 2)
            fats, goods = round(max(70.0, fat - 45 * years + draw.gauss(0, 14))), round(max(20.0, good + 6 * years + draw.gauss(0, 4)))
            row = (f"{40_000 + person}", arm, who, f"{age}", f"{tall}", datetime.date.fromordinal(day).isoformat(), f"{high}/{low}",
                   f"{high / low:.2f}", f"{weight}", f"{weight / (tall / 100) ** 2:.1f}", f"{creatinine}",
                   f"{round(_filtration(creatinine, age, who))}", f"{fats}", f"{goods}", f"{fats / goods:.1f}",
                   f"{round(100 + 0.5 * (weight - 88) + sweet - 6 * years + draw.gauss(0, 9))}", f"{amount}", f"{amount / weight:.1f}")
            for name, cell in zip(names, row, strict=True):
                table[name] += [cell]
            day += draw.randint(60, 190)
    return table


def _off_its_row(table: Table) -> "dict[str, float]":
    """How far each number worked out from others stands from what its row says, in per cent, in the mean."""
    said: "dict[str, list[float]]" = {name: [] for name in FOLLOWING}
    for row in range(len(table["person"])):
        value = {name: float(table[name][row]) for name in table if name not in ("arm", "who", "seen", "pressure")}
        high, low = (float(part) for part in table["pressure"][row].split("/"))
        for name, says in (("mass", value["weight"] / (value["tall"] / 100) ** 2), ("quotient", high / low),
                           ("filtration", _filtration(value["creatinine"], int(value["age"]), table["who"][row])),
                           ("ratio", value["fat"] / value["good"]), ("per_kilogram", value["amount"] / value["weight"])):
            said[name] += [100 * abs(value[name] / says - 1)]
    return {name: sum(said[name]) / len(said[name]) for name in said}


def _yearly(table: Table, name: str) -> float:
    """A number's change a year inside a patient of the new arm."""
    visits: "dict[str, list[tuple[float, float]]]" = {}
    for person, arm, seen, cell in zip(table["person"], table["arm"], table["seen"], table[name], strict=True):
        if arm == "new":
            visits.setdefault(person, []).append((datetime.date.fromisoformat(seen).toordinal() / 365.25, float(cell)))
    across = along = 0.0
    for listed in visits.values():
        when, value = (sum(each[at] for each in listed) / len(listed) for at in (0, 1))
        across += sum((time - when) * (other - value) for time, other in listed)
        along += sum((time - when) ** 2 for time, _other in listed)
    return across / along


def _laid_on(real: Table, twin: Table, held: "frozenset[str]" = frozenset()) -> "tuple[dict[str, typing.Any], Table]":
    """The courses a table's record holds, and a twin with them laid on it."""
    zone = C.zone_from_columns(real, "person")
    assert zone is not None
    kept = C.zone_by_role(zone, {R.ZONE: {"columns": [{"name": "pressure", "kind": R.PAIR, "separator": "/", "of": 2}]}})
    work = {name: [*cells] for name, cells in twin.items()}
    _codes, members = C._patients_of(work["person"])
    C._courses_laid(kept, work, members, 5, held)
    assert {name: collections.Counter(cells) for name, cells in work.items()} == {
        name: collections.Counter(cells) for name, cells in twin.items()}
    return typing.cast("dict[str, typing.Any]", kept[C.LAID]), work


def _visits_dealt(table: Table) -> Table:
    """Every patient's visits, but for their dates, dealt anew over its own rows: each row keeps what it says, no number a course."""
    draw = random.Random("its own rows")
    rows_of: "dict[str, list[int]]" = {}
    for row, person in enumerate(table["person"]):
        rows_of.setdefault(person, []).append(row)
    source = {taker: giver for rows in rows_of.values() for taker, giver in zip(rows, draw.sample(rows, len(rows)), strict=True)}
    return {name: cells if name == "seen" else [cells[source[row]] for row in range(len(cells))] for name, cells in table.items()}


def test_a_number_worked_out_from_others_of_its_row_stays_with_them() -> None:
    """A body mass index (another line for every patient), a filtration rate (a curve, another for a woman and by age), a ratio of two numbers,
    an amount a kilogram and the quotient of one cell's two numbers go where those they follow go; a sugar that only goes with
    the weight follows nothing. Break: `_ties_read` finding none (off their rows by 0.4, 3.3, 2.8, 2.4 and 1.3 per cent)."""
    real = _worked_out(600)
    laid, twin = _laid_on(real, _visits_dealt(real))
    off = _off_its_row(twin)
    most = {"mass": 0.3, "filtration": 1.8, "ratio": 1.6, "per_kilogram": 0.6, "quotient": 0.3}
    assert all(off[name] < most[name] for name in most), off
    assert {tie["column"]: {name for name, *_line in tie["by"]} for tie in laid["ties"]} == FOLLOWING
    for name in ("weight", "mass", "creatinine", "filtration", "fat", "good", "ratio", "per_kilogram", "sugar"):
        assert _yearly(twin, name) == pytest.approx(_yearly(real, name), rel=0.08), name


def test_the_courses_part_no_number_from_what_it_follows_on_a_drawn_twin() -> None:
    """The same on a twin whose rows the relations zone drew: no number stands further from what its row says after the courses
    are laid than before. Breaks: `_ties_read` finding none (the filtration rate 5.8 per cent off for 4.0, the ratio 3.9 for
    2.8, the quotient 1.7 for 0.5); a tie without its bends (the filtration rate 4.8 for 4.0)."""
    real = _worked_out(400)
    kinds = {name: R.LABEL if name in ("arm", "who") else R.NUMBER for name in real if name not in ("person", "seen", "pressure")}
    moving = [name for name in real if name not in ("person", "seen", "arm", "who", "age", "tall", "amount")]
    drawn = _twin(_zone(real, kinds, {"pressure": SLASH}, "person"), _shuffled(real, *moving))
    _laid, twin = _laid_on(real, drawn)
    before, after = _off_its_row(drawn), _off_its_row(twin)
    assert all(after[name] < 1.02 * before[name] for name in FOLLOWING), (before, after)
    for name in ("weight", "mass", "filtration", "ratio"):
        assert _yearly(twin, name) == pytest.approx(_yearly(real, name), rel=0.12), name


def test_a_number_that_must_stay_keeps_what_it_follows() -> None:
    """A body mass index another step holds on its rows keeps the weight there too, and the amount a kilogram that follows the
    weight; the rest is laid. Break: what a held number follows moved without it."""
    real = _worked_out(300)
    stood = _visits_dealt(real)
    _laid, twin = _laid_on(real, stood, frozenset({"mass"}))
    assert twin["mass"] == stood["mass"] and twin["weight"] == stood["weight"]
    assert twin["creatinine"] != stood["creatinine"] and _off_its_row(twin)["per_kilogram"] < 0.8
