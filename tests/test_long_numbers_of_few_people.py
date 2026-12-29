"""No long number of one patient stands in the twin (version 0.1.1, plan P4-D654).

The twin is worked out from the description and the private record, and both hold numbers of the real table as they
stand. A percentile is read between two rows, and a patient with many rows fills a hundredth of a column alone: the
percentile is then that patient's own number. A measurement of a thousand different spellings or fewer is dealt back
spelling by spelling, whoever holds them. Of an age or a sodium that says nothing; a predicted risk of 17 figures is one
person's as a record number is. Version 0.1.0 wrote such numbers as they stand: 2 to 4 real risks on 1,850 to 4,074 of
38,290 rows of a public table of intensive care treatments, and on an invented one every one of 896 levels.

Now the describing step names, in the record kept on the computer, which of the numbers the two hold belong to one to
ten people, and the finished twin moves each of those a little way toward the next number, all its cells together. What
stays as it was, cell for cell: a number the floor's people share, a whole number (a code, a date in figures) and a
short number as a computer stored it (12.4 read back as 12.39999962) or as a column of six places writes it (12.400000).
"""

from __future__ import annotations

import collections
import copy
import dataclasses
import datetime
import random
import struct
import typing

import pytest

import rare_values_shapes as S
from synthtwin import cli, contract, dialect, generation, inside, inside_text, parsing, taxonomy, twinstore

FLOOR = 11
ROWS = 20_000
WHOLE = ("1234567", "20230401", "20230401.0", "1.2345678E7", "00093005801")
UNIT = " mL/h"
Table = dict[str, typing.Any]


# -- what a long number is, and where it goes ------------------------------------------------------------------------


def test_what_a_long_number_is() -> None:
    """Mutants: whole numbers read as long -- a date in figures would be moved; the four bytes not looked at --
    12.39999962 would be."""
    for text in ("0.0561234567890123", "5.61234567890123E-2", "123.4567", "36.66666667", "-0.1234567", "1,234.5678901"):
        assert inside_text.long_number(text), text
    for text in (*WHOLE, "12.4", "0.123456", "12.400000", "12.399999999999999", "ORAL", ""):
        assert not inside_text.long_number(text), text
    draw = random.Random(1)
    for _each in range(5_000):
        figures = draw.randint(1, 5)
        short = float(f"{draw.uniform(1, 10):.{figures - 1}f}e{draw.randint(-6, 6)}")
        stored = struct.unpack("f", struct.pack("f", short))[0]
        for places in (7, 8, 11, 16):
            assert not inside_text.long_number(f"{stored:.{places}e}"), (short, places)


def test_noughts_at_the_end_are_figures_where_the_column_measures_them() -> None:
    """`523.4870` is one patient's as `523.4871` is, in a column read to the fourth place; `12.400000` is a short number
    in a column of short numbers written to six places, and `12.50000000` one in a column stored in four bytes.

    Mutant: the column not asked -- one number in ten of a measured column would stand in the twin as it is."""
    draw = random.Random(3)
    measured = [f"{number / 10_000:.4f}" for number in draw.sample(range(1_000_000, 9_999_999), 2_000)] + ["523.4900"]
    six_places = [f"{number / 10:.6f}" for number in range(100, 999)] + ["12.345678"]
    stored = [f"{struct.unpack('f', struct.pack('f', number / 10))[0]:.8f}" for number in range(100, 999)]
    for cells, named in ((measured, {float(cell) for cell in measured}), (six_places, {12.345678}), (stored, set())):
        people: "list[object]" = [*range(len(cells))]
        numbers = {float(cell) for cell in cells}
        assert {*inside_text.long_numbers_of_few(cells, numbers, [people], FLOOR, False)} == named
        assert not inside_text.long_numbers_of_few(cells * FLOOR, numbers, [[*range(len(cells) * FLOOR)]], FLOOR, False)


def _spelled(value: float, kind: str, places: int) -> str:
    if kind == "exponent":
        return f"{value:.{places}E}"
    if kind == "grouped":
        return f"{value:,.{places}f}"
    if kind == "comma":
        return f"{value:.{places}f}".replace(".", ",")
    return repr(value) if kind == "shortest" else f"{value:.{places}f}"


def _read(cell: str, unit: str, comma: bool) -> float:
    bare = cell[: len(cell) - len(unit)] if unit else cell
    found = parsing.parse_number(bare.replace(",", ".") if comma else bare)
    assert found is not None, cell
    return found


def _figures(number: str) -> str:
    return "".join(one for one in number.upper().split("E")[0] if one.isdigit()).lstrip("0")


def test_a_moved_number_keeps_its_form_and_its_place() -> None:
    """600 random columns: every number of few people moves, in all its cells alike, to one no cell holds, that is no
    mark and that differs from it in its first seven figures, before the next mark; its form and its unit stand, and so
    does every cell of another number. It is a number as a computer writes it: past the fifteenth figure most texts are
    none, and a number printed in its shortest spelling stays one.

    Mutants: the place of a mark taken (nought twentieths of the way); the unit read as part of it; the figures taken as
    they are drawn; a spelling longer than the shortest taken."""
    draw = random.Random(7)
    moved = 0
    for trial in range(600):
        kind = draw.choice(("point", "exponent", "grouped", "comma", "shortest"))
        unit = draw.choice(("", "", " mg", "mL/h"))
        places = draw.randint(7, 17) if kind == "exponent" else draw.randint(8, 12)
        size = 10.0 ** draw.randint(-1, 5)
        texts = [_spelled(draw.choice((1, 1, -1)) * draw.lognormvariate(0, 1) * size, kind, places) + unit
                 for _at in range(40)]
        values = [_read(text, unit, kind == "comma") for text in texts]
        marks = sorted(set(values[:20]))
        own = {value for value in marks[:15] if inside_text.long_number(repr(value))}
        cells = [draw.choice(texts) for _row in range(300)]
        empty = [(marks[0], marks[1])]
        written = inside_text.long_numbers_moved(cells, {*marks}, own, empty, {}, trial, kind == "comma")
        assert written is not None
        became: "dict[float, float]" = {}
        for before, after in zip(cells, written):
            old, new = _read(before, unit, kind == "comma"), _read(after, unit, kind == "comma")
            if old not in own:
                assert after == before
                continue
            moved += 1
            assert became.setdefault(old, new) == new and new not in marks
            assert f"{old:.6e}" != f"{new:.6e}" and abs(new - old) <= 0.0226 * abs(old)
            shape = ["9" if one.isdigit() else one for one in before]
            assert ["9" if one.isdigit() else one for one in after] == shape
            figures = _figures(after[: len(after) - len(unit)])
            assert _figures(f"{abs(new):.{len(figures) - 1}e}") == figures
            assert kind != "shortest" or _figures(repr(abs(new))) == figures
            for mark in marks:
                if abs(mark - old) > 2.1e-5 * abs(old):
                    assert (mark - old) * (mark - new) > 0
            if old == marks[1] and f"{old * 0.97:e}"[-3:] == f"{old * 1.03:e}"[-3:]:
                assert new > old  # not into the stretch the column holds nothing in, where the other side keeps its form
        assert len(set(became.values())) == len(became)
    assert moved > 40_000


def test_none_stays_where_every_near_place_is_a_real_number() -> None:
    """900 numbers one after the other, all of them real: each still finds a place that is none of them.

    Mutants: only the places drawn are looked at -- the numbers in the middle of the run stand as they are; the first
    place offered taken whatever number took it before -- two numbers become one."""
    cells = [f"{number / 1000:.3f}" for number in range(4_567_000, 4_567_900)]
    own = {float(cell) for cell in cells}
    written = inside_text.long_numbers_moved(cells, set(), own, [], {}, 0)
    assert written is not None and not [cell for cell in written if float(cell) in own]
    assert len(set(written)) > 0.95 * len(cells) and max(abs(float(cell) / 4567.45 - 1) for cell in written) < 0.03


# Columns whose numbers lie close together far from nought, by their lowest number, their width and their places: day
# numbers with the hour as their fraction, a pressure, a temperature, seconds since 1970, and a column whose numbers
# all share their first nine figures.
CLOSE_TOGETHER = ((44_600.0, 900.0, 6), (980.0, 60.0, 4), (36.0, 0.9, 8), (1.6e9, 3.0e7, 6), (80_000.0, 0.0006, 6))


def test_a_number_stays_among_those_of_its_column() -> None:
    """The description holds more numbers than the column's own: its spread, shares, counts. The way to the next mark is
    measured to the column's own alone, and past the outermost number it is as long as on its other side: no column
    comes out a fiftieth wider, and none loses a value. Before, the lowest day number of a table of 900 days could be
    written 900 days before it.

    Mutants: the numbers past the column's ends taken for its next ones; a twentieth of the number itself past the
    outermost; `80000.000298` moved by one of its seventh figure -- each of the three a column twice as wide or more."""
    for low, width, places in CLOSE_TOGETHER:
        draw = random.Random(17)
        for seed in range(4):
            cells = sorted({f"{low + draw.random() * width:.{places}f}" for _each in range(400)}, key=float)
            values = [float(cell) for cell in cells]
            own = {*values[::4]}
            written = inside_text.long_numbers_moved(cells, own | {width / 3.46, 0.25, 0.5, 11.0, 3.02}, own, [], {}, seed)
            assert written is not None and len({*written}) == len(cells), low
            now = [float(cell) for cell in written]
            assert not {*now} & own, low
            assert min(now) > low - width / 50 and max(now) < low + width * 1.02, (low, min(now), max(now))


def test_a_code_for_an_empty_cell_stays_as_it_is_written() -> None:
    """A blood gas machine writes `-9999.0000` where it read no pressure, in a column read to its fourth place: the
    description names the code, and it measures nobody. It stays on all its cells, no number is written as one, and the
    column does not reach to it: a number near the lowest stays there. The whole way, from the description alone, is
    held by tests/test_zoo_time_readers.py (`..._would_write_a_missing_spelling_is_not_taken`).

    Mutants: the code taken for a number of few people -- every empty cell becomes one made-up number; the code taken
    for the column's lowest number -- the lowest pressure, 980, is written as low as 958."""
    draw = random.Random(19)
    code = "-9999.0000"
    pressures = sorted({f"{980 + 60 * draw.random():.4f}" for _each in range(600)}, key=float)
    cells = [code if row % 7 == 0 else pressures[row % len(pressures)] for row in range(4_000)]
    own = {float(cell) for cell in pressures[::5]} | {float(code)}
    for seed in range(4):
        written = inside_text.long_numbers_moved(cells, {*own}, own, [], {}, seed, False, frozenset({float(code)}))
        assert written is not None
        assert [row for row in range(4_000) if written[row] == code] == [row for row in range(4_000) if row % 7 == 0]
        now = [float(cell) for cell in written if cell != code]
        assert not {*now} & (own - {float(code)}) and min(now) > 980 - 60 / 50


def test_a_full_column_keeps_its_count_of_different_values() -> None:
    """1,189 numbers one after the other with nine places free among them, three of them few people's: each finds a free
    place, among them or right past an end. Where nine in ten places are held, every one does.

    Mutant: no second look -- of the three numbers each is written as another cell's, and the column holds 1,186
    different values for the 1,189 its description counts."""
    run = [f"80000.{number:06d}" for number in range(1, 1_199) if number % 131 != 5]
    own = {float(run[at]) for at in (290, 580, 870)}
    written = inside_text.long_numbers_moved(run, {*own}, own, [], {}, 0)
    assert written is not None and len({*written}) == len(run) and not {float(cell) for cell in written} & own
    assert 79_999.9999 < min(float(cell) for cell in written) and max(float(cell) for cell in written) < 80_000.0013
    draw = random.Random(23)
    held = [f"{1013 + number / 10_000:.4f}" for number in range(20_000) if draw.random() < 0.9]
    own = {float(cell) for cell in held[::100]}
    written = inside_text.long_numbers_moved(held, {*own}, own, [], {}, 0)
    assert written is not None and len({*written}) == len(held) and not {float(cell) for cell in written} & own


def test_a_number_written_twice_stays_one() -> None:
    """The first column writes each of its 200 numbers two ways, `523.4871` and `523.48710`, and both move alike. The
    second holds them among 200 of its own, so each has other neighbours there: it is written as the first wrote it.

    Mutants: a spelling at a time moved -- one number becomes two; each column moved on its own -- half of the copies
    are copies no more."""
    draw = random.Random(11)
    cells = [f"{draw.uniform(100, 999):.4f}" for _each in range(400)]
    twice = [f"{cell}0" for cell in cells[:200]]
    given: "dict[float, tuple[int, int]]" = {}
    written = [inside_text.long_numbers_moved(some, {float(cell) for cell in some}, {float(cell) for cell in some}, [],
                                              given, 0) for some in ([*cells[:200], *twice], cells)]
    assert written[0] is not None and written[1] is not None
    assert written[0][200:] == [f"{cell}0" for cell in written[0][:200]]
    assert written[1][:200] == written[0][:200] and not {*written[1]} & {*cells}


def test_a_number_is_looked_for_wherever_it_is_stored() -> None:
    """Under any key, at any depth, as a number or spelled out, with a unit, with a decimal comma.

    Mutant: the numbers alone read and not the texts -- a measurement's own spellings would be named by nobody."""
    held = {"a": [{"0.1234567": 1.5}, (2, [3.25, "12.34567 mg"])], "b": "1.234,5678", "c": True, "d": None, "e": "ORAL 5"}
    found = inside_text.numbers_stored(held)
    assert {0.1234567, 1.5, 3.25, 12.34567, 1234.5678} <= found
    assert 5.0 not in found and 1.0 not in found and 2.0 not in found


def test_a_number_is_read_however_much_stands_beside_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """A field of a fixed width is filled with spaces, before the number, after it or before its unit, or with noughts;
    a laboratory writes one page beside every result. Of 20,000 cells, the 200 that hold the number of one of 2,000
    patients so are found, in the column and where the record keeps a cell as it is spelled, and each number is moved,
    its cell as long as it was. A record's filter holds no number, whatever its figures spell, nor does a text whose
    search is given up.

    Mutants: a cell of more than 1,000 characters not read -- none of the 200 found, and each written as it stands; any
    `e` taken for the mark of a fraction -- a number found in the filter; the search given up not caught -- the run
    stops."""
    draw = random.Random(13)
    own = [f"{number / 10_000:.4f}" for number in draw.sample(range(1_000_000, 2_000_000), 200)]
    numbers = {float(text) for text in own}
    patients: "list[object]" = [row % 2_000 for row in range(ROWS)]
    page = "By the equation of the year on the form. " * 40
    for before, after in ((" " * 1_000, ""), ("", " " * 1_000), ("", " " * 1_000 + "kg"), ("0" * 1_000, ""), (page, "")):
        cells = ["36.6" if row % 100 else f"{before}{own[row // 100]}{after}" for row in range(ROWS)]
        assert inside_text.numbers_stored({cells[0]: [cells[100]]}) == {float(own[0]), float(own[1])}
        assert {*inside_text.long_numbers_of_few(cells, numbers, [patients], FLOOR, False)} == numbers
        written = inside_text.long_numbers_moved(cells, numbers, numbers, [], {}, 0)
        assert written is not None and not {cell for cell in written if inside_text._long_value(cell, False) in numbers}
        assert [len(cell) for cell in written] == [len(cell) for cell in cells]
        assert all(one == other for row, (one, other) in enumerate(zip(cells, written)) if row % 100)
    assert not inside_text.numbers_stored(["0123456789e" * 12_000])
    monkeypatch.setattr(taxonomy, "SPLIT_SEARCH_CHARACTERS", 1_000)
    assert not inside_text.numbers_stored(["9" * 2_000 + "e5x 1.5"])


def test_which_columns_are_read_for_them() -> None:
    """Measurements, bare or with a unit, labels with numbers among them, what the record models as a number, and the
    results of a long table, whose own block describes only the rows that name no test; names, codes and dates are not.

    Mutant: the long table's column left out."""
    for block in ({"role": "continuous"}, {"role": "affixed_number"}, {"role": "empty", "keyed_by": "test"},
                  {"role": "categorical", "n_numeric": 3}):
        assert cli._long_numbers_read_on(block, False), block
    for block in ({"role": "categorical", "n_numeric": 0}, {"role": "identifier"}, {"role": "date", "keyed_by": ""}, None):
        assert not cli._long_numbers_read_on(block, False), block
        assert cli._long_numbers_read_on(block, True), block


def test_every_row_a_person_of_its_own_reads_its_rows() -> None:
    """With no record to ask, a number at two points of the column is held by the rows between them: 200 of 20,000.

    Mutant: one point enough -- a single row's number would be called shared."""
    points: "list[float | None]" = [float(at) for at in range(101)]
    points[41] = points[42] = 40.0
    assert generation._held_by_rows(points, 20_000, FLOOR) == {40.0}
    assert generation._held_by_rows(points, 500, FLOOR) == set()
    points[41] = None
    assert generation._held_by_rows(points, 20_000, FLOOR) == set()


# -- two invented tables, described and drawn ------------------------------------------------------------------------


def _stays() -> "tuple[list[str], list[list[str]], Table]":
    """Rows of the stays of 1,500 invented patients. One value a stay: a risk of 17 figures (`-1` where nobody worked it
    out), a flow of 9 figures beside its unit, a level such as `523.4871` that 300 short stays have, the same level
    copied in a second column, a weight stored in four bytes. One value a row: a temperature in Celsius worked out from
    Fahrenheit and a factor of 40, both shared by many patients.

    One patient has a stay of 1,600 rows and another of 40, and a second one 700 and 30: 8 and 3 rows in 100 are one
    stay's own risk. A level is on fewer rows than the floor, so no band joins it and it is dealt back as written."""
    draw = random.Random(20261224)
    header = ["patient", "day", "risk", "flow", "level", "level_again", "celsius", "factor", "stored", "ward"]
    factors = [f"{draw.uniform(100, 999):.4f}" for _each in range(40)]
    rows: "list[list[str]]" = []
    given = [0]

    def stay(who: int, many: int) -> None:
        given[0] += 1
        risk = "-1" if given[0] > 4 and draw.random() < 0.2 else f"{draw.betavariate(1.2, 9):.17g}"
        flow = f"{draw.uniform(1, 90):.8f}{UNIT}"
        level = f"{draw.uniform(100, 999):.4f}" if 4 < given[0] <= 304 else ""
        stored = struct.unpack("f", struct.pack("f", draw.randint(200, 900) / 10))[0]
        first = datetime.date(2023, 1, 1) + datetime.timedelta(days=draw.randrange(600))
        for row in range(many):
            fahrenheit = draw.choice([97.0 + at / 10 for at in range(30)])
            rows.append([f"P{300000 + 7 * who}", f"{first + datetime.timedelta(days=row // 4)}", risk, flow, level, level,
                         f"{(fahrenheit - 32) * 5 / 9:.8f}", draw.choice(factors), f"{stored:.8f}",
                         draw.choice(("North", "South", "East"))])

    for who, sizes in ((0, (1_600, 40)), (1, (700, 30))):
        for many in sizes:
            stay(who, many)
    who = 2
    while len(rows) < ROWS:
        for _stay in range(draw.randint(1, 3)):
            stay(2 + who % 1_498, draw.randint(2, 9))
        who += 1
    del rows[ROWS:]
    kinds = {"ward": S.LABEL, **{name: S.VALUE for name in header[2:9]}}
    return header, rows, {"person": "patient", "declared": ["--person", "patient"], "kinds": kinds}


def _results() -> "tuple[list[str], list[list[str]], Table]":
    """A long table: each row one result of one of three tests, its name beside it. A clearance worked out to 9 figures
    is one patient's own, a temperature in Celsius many patients', a weight is short. One patient fills 900 rows."""
    draw = random.Random(20261225)
    header = ["patient", "test", "result"]
    rows: "list[list[str]]" = []
    for who in range(1_300):
        own = f"{draw.uniform(20, 140):.7f}"
        for _row in range(900 if who == 0 else 15):
            test = draw.choice(("Clearance", "Temperature", "Weight"))
            result = {"Clearance": own, "Temperature": f"{(97 + draw.randrange(30) / 10 - 32) * 5 / 9:.7f}",
                      "Weight": f"{draw.uniform(45, 120):.1f}"}[test]
            rows.append([f"P{300000 + 7 * who}", test, result])
    draw.shuffle(rows)
    return header, rows, {"person": "patient", "declared": ["--person", "patient"], "kinds": {"test": S.KEY, "result": S.VALUE}}


def _described(folder: typing.Any, shape: "tuple[list[str], list[list[str]], Table]") -> Table:
    """A table described by the command, with its private record, and one twin drawn beside it; and, for each time the
    record was written, whether it named the long numbers (`named`)."""
    named: "list[bool]" = []
    write = inside.write_record

    def noted(record: Table, target: typing.Any, places: typing.Any = None) -> object:
        if f"{target}".endswith(inside.SUFFIX):
            named.append(inside_text.LONG_ZONE in record["zones"])
        return write(record, target, places)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        patch.setattr(inside, "write_record", noted)
        found = typing.cast(Table, S.run(folder, shape))
        found["record"] = inside.load_record(sorted(S.places(folder).private.glob(f"*{inside.SUFFIX}"))[0])
    found["named"] = named
    found["path"] = f"{folder / 'out' / 'sweep-profile.json'}"
    return found


@pytest.fixture(scope="module")
def stays(tmp_path_factory: pytest.TempPathFactory) -> Table:
    return _described(tmp_path_factory.mktemp("stays"), _stays())


@pytest.fixture(scope="module")
def results(tmp_path_factory: pytest.TempPathFactory) -> Table:
    return _described(tmp_path_factory.mktemp("results"), _results())


def _drawn(table: Table, record: object, seed: int) -> "dict[str, list[str]]":
    twin, _inside = cli._twin_drawn(table["path"], contract.load_profile(table["path"]), record, seed)
    return {name: twinstore.column_cells(twin.held_columns[at]) for at, name in enumerate(twin.names)}


def _before(table: Table) -> Table:
    """The record as version 0.1.0 wrote it: no word of its long numbers."""
    record = copy.deepcopy(table["record"])
    del record["zones"][inside_text.LONG_ZONE]
    return typing.cast(Table, record)


def _long(cell: str) -> "float | None":
    """A cell's number, its unit aside, where it is written with a fraction and seven figures or more; else None."""
    bare = cell[: -len(UNIT)] if cell.endswith(UNIT) else cell
    figures = bare.replace(".", "").lstrip("-0")
    return float(bare) if "." in bare and len(figures) >= 7 else None


def _by_people(table: Table, name: str) -> "tuple[set[float], set[float]]":
    """The real column's long numbers that fewer than the floor's patients hold, and those they share."""
    at = table["header"].index(name)
    people: "dict[float, set[str]]" = collections.defaultdict(set)
    for row in table["real"]:
        number = _long(row[at])
        if number is not None:
            people[number].add(row[0])
    return ({number for number in people if len(people[number]) < FLOOR},
            {number for number in people if len(people[number]) >= FLOOR})


OWN = ("risk", "flow", "level", "level_again")
SHARED = ("celsius", "factor", "stored")


def test_no_long_number_of_one_patient_stands_in_the_twin(stays: Table) -> None:
    """Two twins each: beside the record, beside one written by version 0.1.0, from the description alone.

    Mutant: `generation.long_numbers_moved` answering nothing -- 0.1.0's twins: every one of 300 levels on 1,668 rows,
    five real risks on 2,449, eleven flow rates."""
    held = {name: _by_people(stays, name) for name in OWN}
    assert all(len(own) >= 300 and not shared for own, shared in held.values())
    for way, record in (("record", stays["record"]), ("0.1.0's record", _before(stays)), ("alone", None)):
        for seed in range(2):
            twin = _drawn(stays, record, seed)
            for name in OWN:
                assert not {cell for cell in twin[name] if _long(cell) in held[name][0]}, (name, way, seed)


def test_a_record_nobody_can_read_hides_them_all_the_same(stays: Table) -> None:
    """A record whose zone of long numbers is damaged names nobody's: every long number it holds is moved.

    Mutant: the twin left as it was drawn -- as many real numbers as version 0.1.0 wrote."""
    damaged = copy.deepcopy(stays["record"])
    damaged["zones"][inside_text.LONG_ZONE]["columns"]["risk"]["own"] = ["no number"]
    twin = _drawn(stays, damaged, 0)
    for name in OWN:
        own, _shared = _by_people(stays, name)
        assert not {cell for cell in twin[name] if _long(cell) in own}, name


def test_numbers_many_patients_share_stay(stays: Table, monkeypatch: pytest.MonkeyPatch) -> None:
    """Beside its record every other column is, cell for cell, what it was, and so are the cells of the four columns
    that held no such number; the copied level still is the level on every row where it was.

    Mutant: the holders not counted -- the temperatures and the factors move."""
    after = _drawn(stays, stays["record"], 0)
    monkeypatch.setattr(generation, "long_numbers_moved", lambda *_given: {})
    before = _drawn(stays, stays["record"], 0)
    for name in before:
        if name not in OWN:
            assert after[name] == before[name], name
            continue
        own, _shared = _by_people(stays, name)
        real = [_long(cell) in own for cell in before[name]]
        assert any(real), name
        assert all((was == now) != moves for was, now, moves in zip(before[name], after[name], real)), name
        assert len(set(after[name])) == len(set(before[name])), name
    for name in SHARED[:2]:
        _own, shared = _by_people(stays, name)
        assert sum(1 for cell in after[name] if _long(cell) in shared) > 0.9 * ROWS
    copied = [one == two for one, two in zip(before["level"], before["level_again"])]
    assert copied == [one == two for one, two in zip(after["level"], after["level_again"])]
    assert sum(1 for one, two in zip(after["level"], after["level_again"]) if one and one == two) > 1_000


def test_the_record_names_them_all_and_no_other(stays: Table) -> None:
    """A column of long numbers has an entry, any other none; an entry names every number of few patients that any other
    part of the record, or the description, holds: the zone is written last, once every other stands.

    Mutant: written before the patients' visits are -- the numbers these keep are read by nobody."""
    zones = stays["record"]["zones"]
    named = inside_text.long_columns(zones)
    assert named is not None and set(named) == {*OWN, "celsius", "factor"}
    assert stays["named"][-3:] == [False, False, True]
    stored = inside_text.numbers_stored([{zone: zones[zone] for zone in zones if zone != inside_text.LONG_ZONE},
                                         stays["profile"]])
    for name in named:
        own, _shared = _by_people(stays, name)
        assert named[name] == ({number for number in own if number in stored}, False), name
    assert len(named["level"][0]) == len(_by_people(stays, "level")[0]) and "trajectories" in zones


def test_a_long_table_keeps_none_either(results: Table, monkeypatch: pytest.MonkeyPatch) -> None:
    """The results of three tests in one column: no patient's own clearance stands, and every temperature does.

    Mutant: the step answering nothing -- eleven real clearances on 66 rows as version 0.1.0 draws the table."""
    own, shared = _by_people(results, "result")
    assert len(own) > 1_200 and shared
    for record in (results["record"], _before(results), None):
        for seed in range(2):
            assert not {cell for cell in _drawn(results, record, seed)["result"] if _long(cell) in own}, (record is None, seed)
    after = _drawn(results, results["record"], 0)["result"]
    monkeypatch.setattr(generation, "long_numbers_moved", lambda *_given: {})
    before = _drawn(results, results["record"], 0)["result"]
    assert sum(1 for cell in after if _long(cell) in shared) > 6_000
    assert all(was == now for was, now in zip(before, after) if _long(was) in shared)


def test_a_file_sorted_by_such_a_column_stays_sorted(stays: Table) -> None:
    """The same stays, their file said to be sorted by the risk: a risk moved past a made-up one takes its row along.

    Mutant: the rows not sorted again after the move."""
    loaded = contract.load_profile(stays["path"])
    order = dialect.RowOrder(column=3, direction=dialect.ASCENDING, collation=dialect.COLLATION_NUMBER)
    form = dataclasses.replace(loaded.source.dialect, row_order=order)
    by_risk = dataclasses.replace(loaded, source=dataclasses.replace(loaded.source, dialect=form))
    twin, _inside = cli._twin_drawn(stays["path"], by_risk, stays["record"], 0)
    risks = [float(cell) for cell in twinstore.column_cells(twin.held_columns[2])]
    assert risks == sorted(risks) and len(set(risks)) > 100


def test_the_report_says_which_column(stays: Table) -> None:
    said = " ".join(stays["report"].split())
    assert " ".join(generation.LONG_NUMBERS_NOTE.split()) in said
