"""No whole number that is one patient's code is written, in whatever column of numbers it stands (version 0.1.1, plan P4-D784, second part).

A record's number, a health plan's, a device's serial number in a column of plain numbers is read as a measurement wherever nobody says what it
is, and the twin drew it between the real ones: where 20,000 patients have as many numbers of five figures, one made-up cell in three was a
real patient's. One fact tells such a column from a measurement, and no name: a number is given out, so two patients never have the same one, or a
household does, while measurements meet as often as chance has it on a scale so fine (`inside_text.own_codes_entry`). Each number that few real
people have is written as the nearest that nobody has, the same on all rows and in every column (`inside_text.own_codes_moved`). A column
whose own name says postal codes holds no real one, and each stays in its area. The codes of diagnoses, procedures, medicines and items stay as they
are. Every number here is invented.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import dataclasses
import io
import json
import math
import pathlib
import random
import re
import statistics
import types
import typing

import pytest

from synthtwin import cli, generation, inside, inside_text, installation, twin_checks, twinstore

FLOOR = 11
# People and rows of each: once a patient, at a few visits, at many.
SHAPES = ((20000, 1), (5000, 4), (1000, 20))


def _households(people: int, draw: random.Random) -> "list[int]":
    """Each person's household: of one to three."""
    found: "list[int]" = []
    while len(found) < people:
        found += [len(set(found)) if not found else found[-1] + 1] * draw.choice((1, 1, 2, 2, 3))
    return found[:people]


def _given_out(kind: str, people: int, seed: int = 1) -> "list[int]":
    """The number of each person: one alone has it, or a household."""
    draw = random.Random(seed)
    if kind == "a record's number":
        return draw.sample(range(10000, 10000 + max(89999, 3 * people)), people)
    if kind == "a record's number, no gap left":
        return draw.sample(range(40001, 40001 + people), people)
    if kind == "an account's number":
        return draw.sample(range(10000000, 99999999), people)
    if kind == "a device's serial number":
        return draw.sample(range(100000, 999999), people)
    homes = _households(people, draw)
    of = draw.sample(range(1000000, 9999999), homes[-1] + 1)
    return [of[home] for home in homes]


GIVEN_OUT = ("a record's number", "a record's number, no gap left", "an account's number", "a device's serial number", "a household's plan number")


def _lognormal(draw: random.Random, middle: float, spread: float) -> int:
    return round(math.exp(draw.gauss(math.log(middle), spread)))


MEASURED: "dict[str, typing.Callable[[random.Random], int]]" = {
    "a birth weight in grams": lambda draw: max(500, round(draw.gauss(3300, 520))),
    "a yearly income": lambda draw: _lognormal(draw, 45000, 0.5),
    "a yearly income, half of them rounded": lambda draw: round(_lognormal(draw, 45000, 0.5), -3 if draw.random() < 0.5 else 0),
    "platelets in full": lambda draw: 1000 * max(150, min(400, round(draw.gauss(260, 55)))),
    "platelets counted one by one": lambda draw: max(20000, round(draw.gauss(260000, 55000))),
    "opioids in a year": lambda draw: _lognormal(draw, 26000, 0.6),
    "charges of a stay": lambda draw: _lognormal(draw, 28000, 0.7),
    "seconds of an operation": lambda draw: _lognormal(draw, 7200, 0.5),
    "steps in a day": lambda draw: max(200, round(draw.gauss(7200, 2600))),
}


def _catalogue(kind: str, draw: random.Random) -> "tuple[list[int], float]":
    """The codes of a catalogue, the commonest first, and how steeply they fall off: a long rare tail in each."""
    if kind == "diagnoses of five figures":
        return draw.sample(range(10000, 99999), 2500), 1.0
    if kind == "procedures":
        return draw.sample(range(10021, 69990), 700) + draw.sample(range(70010, 99607), 500), 1.0
    if kind == "medicines of eleven figures":
        return [62935000000 + 1000 * each for each in draw.sample(range(100000), 1200)], 1.0
    if kind == "items of a store":
        return draw.sample(range(30001, 34000), 900), 0.9
    if kind == "implants, each rarely used":
        return draw.sample(range(400000, 499999), 3000), 0.5
    return draw.sample(range(20001, 20999), 260), 0.8


CATALOGUES = ("diagnoses of five figures", "procedures", "medicines of eleven figures", "items of a store", "implants, each rarely used",
              "tests by their number", "spare parts, one in ten used once")


def _dealt(kind: str, count: int, seed: int) -> "list[int]":
    draw = random.Random(seed)
    if kind == "spare parts, one in ten used once":
        # ...no two of the rare ones on one person, as if they were given out; but most people have a common one.
        rare = draw.sample(range(50001, 50001 + count // 8), count // 10)
        common = draw.choices(range(20001, 20001 + max(20, count // 100)), k=count - len(rare))
        return draw.sample(rare + common, count)
    codes, steep = _catalogue(kind, draw)
    return draw.choices(codes, [1 / (at + 1) ** steep for at in range(len(codes))], k=count)


def _few(cells: "typing.Sequence[object]", people: "list[int]") -> "set[str]":
    """The cells that one to ten people have."""
    held: "dict[str, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, people):
        held[f"{cell}"].add(person)
    return {cell for cell in held if len(held[cell]) < FLOOR}


def _written(cells: "list[str]", twin: "list[str]", people: "list[int] | None", place: bool = False) -> "list[str]":
    """The twin's cells after the last step, by what the record keeps of the real ones."""
    entry = inside_text.own_codes_entry(cells, people, FLOOR, place)
    assert entry is not None
    return inside_text.own_codes_moved({"code": twin}, {"code": entry}, {}, {}).get("code", twin)


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("kind", GIVEN_OUT)
def test_numbers_given_out_are_read_and_none_is_written(kind: str, shape: "tuple[int, int]") -> None:
    """A twin that holds a real patient's number in every cell holds none after the last step, each moved by a little. MUTANT: a column asked
    for numbers of one person alone, by which a household's plan stayed; one asked only for what chance would make of its pairs, by which
    numbers without a gap stayed."""
    people = [person for person in range(shape[0]) for _row in range(shape[1])]
    own = _given_out(kind, shape[0])
    cells = [f"{own[person]}" for person in people]
    twin = cells[::-1]
    after = _written(cells, twin, people)
    assert not set(after) & _few(cells, people)
    moved = [abs(int(one) - int(other)) for one, other in zip(after, twin)]
    # ...without a gap every one has to go past the least or the largest.
    assert statistics.fmean(moved) <= (shape[0] if kind.endswith("no gap left") else 5)


@pytest.mark.parametrize("anew", (False, True))
@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("kind", list(MEASURED))
def test_a_measurement_is_no_code(kind: str, shape: "tuple[int, int]", anew: bool) -> None:
    """Weights, incomes, counts and charges, kept on a patient's rows or new on each, are nobody's numbers. MUTANT: how often chance puts two
    people on one number not asked (`_shared_by_chance`), by which every income and charge was read as given out."""
    draw = random.Random(5)
    people = [person for person in range(shape[0]) for _row in range(shape[1])]
    own = [MEASURED[kind](draw) for _person in range(shape[0])]
    cells = [f"{MEASURED[kind](draw) if anew else own[person]}" for person in people]
    assert inside_text.own_codes_entry(cells, people, FLOOR) is None


@pytest.mark.parametrize("anew", (False, True))
@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("kind", CATALOGUES)
def test_the_codes_of_a_catalogue_are_nobody_s(kind: str, shape: "tuple[int, int]", anew: bool) -> None:
    """Diagnoses, procedures, medicines, items and implants with a long rare tail stand as they are: a code one figure off is no code or another
    illness. MUTANT: the share of a column's numbers in few hands not asked, or two in three with the others left out."""
    people = [person for person in range(shape[0]) for _row in range(shape[1])]
    own = _dealt(kind, shape[0], 3)
    every = _dealt(kind, len(people), 4)
    cells = [f"{every[row] if anew else own[person]}" for row, person in enumerate(people)]
    assert inside_text.own_codes_entry(cells, people, FLOOR) is None


def test_one_number_stays_one_in_every_column_and_row() -> None:
    """A record's number and the same numbers in a second column, in other rows: each is written as one other number wherever it stands, no two
    as one, so rows join as they did and the count of different values stands. MUTANT: each column moved by itself."""
    people = [person for person in range(5000) for _row in range(4)]
    own = _given_out("a record's number", 5000)
    cells = [f"{own[person]}" for person in people]
    # ...the second column in other rows, and only of one patient in three.
    later = [cell if at // 4 % 3 == 0 else "" for at, cell in enumerate(cells[7:] + cells[:7])]
    entry = inside_text.own_codes_entry(cells, people, FLOOR)
    assert entry is not None
    given: "dict[int, int]" = {}
    after = inside_text.own_codes_moved({"record": cells, "sent_to": later}, {"record": entry, "sent_to": entry}, given, {})
    becomes = dict(zip(cells, after["record"]))
    assert after["record"] == [becomes[cell] for cell in cells] and after["sent_to"] == [becomes[cell] if cell else "" for cell in later]
    assert len(set(becomes.values())) == len(becomes) == 5000 and not set(after["record"]) & set(cells)
    # ...a second look at what was written finds nothing to do, and another column of the same numbers goes to the same ones.
    assert inside_text.own_codes_moved(after, {"record": entry, "sent_to": entry}, given, {}) == {}
    assert inside_text.own_codes_moved({"third": cells}, {"third": entry}, given, {})["third"] == after["record"]


def test_a_number_keeps_how_it_is_written() -> None:
    """Noughts before a number, a point and a nought behind it and spaces around it stay, a code for an empty cell and a word stand. MUTANT: the
    new number written bare."""
    people = [person for person in range(20000)]
    own = random.Random(9).sample(range(1000, 99999), 20000)
    ways = (lambda n: f"{n:07}", lambda n: f"{n}.0", lambda n: f" {n}", lambda n: f"{n}")
    cells = [ways[person % 4](own[person]) for person in people]
    cells[5], cells[9] = "9999", "unknown"
    entry = inside_text.own_codes_entry(cells, people, FLOOR)
    assert entry is not None
    after = inside_text.own_codes_moved({"code": cells}, {"code": entry}, {}, {"code": frozenset({"9999"})})["code"]
    assert after[5] == "9999" and after[9] == "unknown"
    others = [row for row in people if row not in (5, 9)]
    assert all(len(after[row]) == 7 for row in others if row % 4 == 0) and all(after[row].endswith(".0") for row in others if row % 4 == 1)
    assert all(after[row].startswith(" ") for row in others if row % 4 == 2)
    real = {own[row] for row in others}
    assert not any(int(after[row].strip().split(".")[0]) in real for row in others)


@pytest.mark.parametrize("shape", SHAPES)
def test_a_column_named_for_postal_codes_holds_none_and_keeps_its_areas(shape: "tuple[int, int]") -> None:
    """A region's codes, a few of them many patients': each is written as one of its own area that nobody has, two as one where too few are
    left, and those of an area every number of which is somebody's go to the next. The last check frees no real postal code of such a
    column. MUTANT: rare codes alone moved; the nearest number of nobody taken whatever its area."""
    draw = random.Random(2)
    codes = draw.sample(range(50001, 50900), 500) + list(range(51300, 51400))
    own = draw.choices(codes, [1 / (at + 1) ** 0.8 for at in range(len(codes))], k=shape[0])
    people = [person for person in range(shape[0]) for _row in range(shape[1])]
    cells = [f"{own[person]:05}" for person in people]
    after = _written(cells, cells, people, place=True)
    full = len({cell for cell in cells if cell[:3] == "513"}) == 100
    assert not set(after) & set(cells) and full == (shape[0] == 20000) and full == ("513" not in {cell[:3] for cell in after})
    assert all(one[:3] == other[:3] for one, other in zip(after, cells) if not full or other[:3] != "513")
    assert twin_checks.postal_codes_named("home_zip", cells) and not twin_checks.postal_codes_named("v7", cells)


def test_a_long_column_is_read_on_every_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """A table of ten times the rows that are looked at first: every number of the rows in between is kept off as well, and a column of
    measurements is read no further than the first look. MUTANT: the filter made of the rows of that look."""
    monkeypatch.setattr(inside_text, "SAMPLE_CAP", 2000)
    people = [person for person in range(5000) for _row in range(4)]
    own = _given_out("a record's number", 5000)
    cells = [f"{own[person]}" for person in people]
    assert not set(_written(cells, cells, people)) & set(cells)
    looked: "list[int]" = []
    held = inside_text._codes_held

    def counted(cells: "list[str]", rows: "typing.Any", persons: "list[int] | None", floor: int) -> "typing.Any":
        looked.append(len(rows))
        return held(cells, rows, persons, floor)

    monkeypatch.setattr(inside_text, "_codes_held", counted)
    assert inside_text.own_codes_entry([f"{120 + row % 50}" for row in range(20000)], people, FLOOR) is None and looked == [2000]


def test_what_is_worked_out_from_such_numbers_stays() -> None:
    """Where a measurement is taken for a code all the same, no figure moves: incomes to the dollar of 3,000 patients, each nobody else's.
    MUTANT: a number drawn anew between the least and the largest in place of the nearest."""
    draw = random.Random(4)
    own = draw.sample(range(20000, 90000), 3000)
    outcome = [value / 9000 + draw.gauss(0, 2) for value in own]
    cells = [f"{value}" for value in own]
    after = [int(cell) for cell in _written(cells, cells, None)]
    assert abs(statistics.fmean(after) - statistics.fmean(own)) < 5 and abs(statistics.pstdev(after) - statistics.pstdev(own)) < 5
    assert abs(statistics.correlation(after, outcome) - statistics.correlation(own, outcome)) < 0.001
    assert min(own) <= min(after) and max(after) <= max(own)


def test_the_report_prints_no_percentile_whole() -> None:
    """A percentile of such a column is a real patient's number: its last two figures are printed as noughts. MUTANT: the text left as it is."""
    assert inside_text.without_last_figures("40172") == "40100"
    assert inside_text.without_last_figures("between 40172.5 and 91") == "between 40100 and 0"


# -- the shipped commands --------------------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> int:
    """Each open question of the file answered: the numbers are measurements, and no column names anybody. How many were open."""
    if not questions.exists():
        return 0
    document, count = json.loads(questions.read_text(encoding="utf-8")), 0
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                each["your_answer"] = next((word for word in ("no", "measurement", "keep") if word in offered), offered[0])
                count += 1
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    return count


class Walk(typing.NamedTuple):
    """What the commands wrote: the twin's rows, its report, the report of a twin made with a record that says nothing of such columns, what
    the check ended with, and the report line by line."""

    rows: "list[dict[str, str]]"
    report: str
    older: str
    checked: int
    lines: "list[str]"


def _said_of(lines: "list[str]", name: str) -> "set[int]":
    """The whole numbers that stand in the parts of a report that are about one column (`'v7' -- measured numbers` heads one)."""
    said: "set[int]" = set()
    own = False
    for line in lines:
        if line.strip()[:1] == "'":
            own = line.strip().startswith(f"'{name}'")
        if own:
            said |= {int(float(each)) for each in re.findall(r"\d+(?:\.\d+)?", line) if float(each).is_integer()}
    return said


def _walked(tmp_path: pathlib.Path, head: "list[str]", rows: "list[list[object]]") -> Walk:
    """The whole road as a person walks it: describe, answer until nothing is open, make the twin, check it; then a twin of the same
    description beside a record of an earlier version."""
    table, out = tmp_path / "visits.csv", tmp_path / "out"
    out.mkdir()
    with table.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(head)
        writer.writerows(rows)
    questions, twin = out / "visits-questions.json", out / "visits-twin.csv"
    places = inside.Places(tmp_path / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    call = [str(table), "--out-dir", str(out), "--person", "patient_id"]
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        described, ended = cli.main(["profile", *call, "--replace"]), -1
        for _turn in range(6):
            if not _answered(questions) and twin.exists():
                break
            ended = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
        assert described == 0 and ended in (0, 3) and twin.exists(), said.getvalue()[-3000:]
        checked = cli.main(["check", *call])
        written = list(csv.DictReader(twin.open(encoding="utf-8", newline="")))
        lines = (out / "visits-twin-report.txt").read_text(encoding="utf-8").split("\n")
        report = " ".join(" ".join(lines).split())
        kept = sorted(places.private.glob(f"*{inside.SUFFIX}"))[-1]
        before = json.loads(json.dumps(inside.load_record(kept)))
        del before["zones"][inside_text.CODES_ZONE]
        inside.write_record(before, kept, places)
        again = cli.main(["generate", str(out / "visits-profile.json"), "--out-dir", str(out), "--seed", "7", "--replace"])
        assert again in (0, 3), said.getvalue()[-3000:]
        older = " ".join((out / "visits-twin-report.txt").read_text(encoding="utf-8").split())
    assert checked == 0, said.getvalue()[-3000:]
    return Walk(written, report, older, checked, lines)


NOTE, UNREAD = " ".join(generation.CODES_NOTE.split()), " ".join(generation.CODES_UNREAD_NOTE.split())


def _the_same(walk: Walk, name: str, real: "list[int]") -> None:
    """A measurement comes out with its mean and its spread, and nothing is said of it."""
    made = [float(row[name]) for row in walk.rows if row[name]]
    assert abs(statistics.fmean(made) - statistics.fmean(real)) < 0.03 * statistics.fmean(real), name
    assert abs(statistics.pstdev(made) - statistics.pstdev(real)) < 0.06 * statistics.pstdev(real), name


def test_a_twin_of_the_shipped_commands_gives_no_real_number_and_passes(tmp_path: pathlib.Path) -> None:
    """The whole road on 2,000 patients of ten rows: a record's number and the plan of a household under names that say nothing, answered as
    measurements; beside them a weight, an income and a code of a procedure. The twin holds no real number of the first two, each the
    patient's own on all rows, and passes; the others come out as they did. With a record that says nothing of such columns the report says of the
    record's number to describe the table again. MUTANTS: the entries not written to the record; an older record passed over in silence."""
    draw = random.Random(6)
    people = [person for person in range(2000) for _row in range(10)]
    record, plan = _given_out("a record's number", 2000), _given_out("a household's plan number", 2000, 2)
    grams = [MEASURED["a birth weight in grams"](draw) for _person in range(2000)]
    income = [MEASURED["a yearly income"](draw) for _person in range(2000)]
    procedures = _dealt("procedures", 20000, 8)
    walk = _walked(tmp_path, ["patient_id", "visit", "score", "v7", "v9", "grams", "income", "done"],
                   [[f"P{100000 + 7 * person}", row % 10 + 1, round(draw.gauss(50, 12), 1), record[person], plan[person], grams[person], income[person],
                     procedures[row]] for row, person in enumerate(people)])
    for name, own, least in (("v7", record, 1900), ("v9", plan, 100)):
        assert not {f"{number}" for number in own} & {row[name] for row in walk.rows} and len({row[name] for row in walk.rows}) >= least, name
        assert len({(row["patient_id"], row[name]) for row in walk.rows}) == len({row["patient_id"] for row in walk.rows}), name
    _the_same(walk, "grams", grams)
    _the_same(walk, "income", income)
    _the_same(walk, "done", procedures)
    # ...beside the older record the plans come out as some 170 numbers that ten or twenty patients share each, which say nothing of anybody.
    assert walk.report.count(NOTE) == 2 and UNREAD not in walk.report and walk.older.count(UNREAD) == 1 and NOTE not in walk.older
    # ...its statistics stand there to the hundred, and a patient whose number is a round one may have such a figure.
    for name, own in (("v7", record), ("v9", plan)):
        said = _said_of(walk.lines, name)
        assert len(said) > 10 and not {number for number in own if number % 100} & said, (name, "no real number in the report")


def test_a_number_that_a_later_step_writes_again_gives_place_too(tmp_path: pathlib.Path) -> None:
    """The steps behind the first look can copy a number from one column to another or work one out (`cli._relation_bounds_held`): here one puts
    a patient's own number back into the first cell, and the twin holds it no more. MUTANT: no second look, last of all."""
    record = _given_out("a record's number", 1000)
    draw, before, put = random.Random(12), cli._relation_bounds_held, [0]

    def back(twin: "typing.Any", kept: "dict[str, object]") -> "typing.Any":
        twin = before(twin, kept)
        at = [f"{name}" for name in twin.names].index("v7")
        cells = twinstore.column_cells(twin.held_columns[at])
        put[0] += 1
        return dataclasses.replace(twin, held_columns=(
            *twin.held_columns[:at], twinstore.held_column([f"{record[0]}", *cells[1:]]), *twin.held_columns[at + 1:]))

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_relation_bounds_held", back)
        walk = _walked(tmp_path, ["patient_id", "visit", "score", "v7"], [
            [f"P{100000 + 7 * person}", visit + 1, round(draw.gauss(50, 12), 1), record[person]] for person in range(1000) for visit in range(20)])
    assert put[0] and not {f"{number}" for number in record} & {row["v7"] for row in walk.rows}


def test_what_ties_a_number_to_another_stands_on_every_row(tmp_path: pathlib.Path) -> None:
    """20,001 patients, one row each. A block of numbers given out stands in three columns: its first number, how many follow it, and its last
    number, never below the first one, which the description works out by that rule. In three more a record's number, a count and their total,
    which many patients share and is nobody's own. The twin holds no real number of the three columns of codes, the one worked out among them,
    and the order and both sums stand on every row of it. MUTANTS: the look before the steps that hold orders and sums left out, so a number
    moved behind them no longer fits its total; the look behind them left out, and a sum writes a real last number; a last number that moves
    without its first one; the column worked out passed over."""
    draw = random.Random(21)
    at, blocks, records = 100000, [], draw.sample(range(300000, 360000), 20001)
    for person in range(20001):
        first = at + draw.randrange(1, 4)
        at, added = first + draw.choice((1, 2, 3, 5, 9)), draw.randrange(1, 30)
        blocks += [[first, at - first, at, records[person], added, records[person] + added]]
    draw.shuffle(blocks)
    walk = _walked(tmp_path, ["patient_id", "score", "first_no", "more", "last_no", "file_no", "copies", "sheet"],
                   [[f"P{100000 + 7 * person}", round(draw.gauss(50, 12), 1), *blocks[person]] for person in range(20001)])
    for place, name in ((0, "first_no"), (2, "last_no"), (3, "file_no")):
        assert not {f"{block[place]}" for block in blocks} & {row[name] for row in walk.rows}, name
    rows = [[int(row[name]) for name in ("first_no", "more", "last_no", "file_no", "copies", "sheet")] for row in walk.rows]
    assert [row for row in rows if row[0] > row[2]] == []
    assert [row for row in rows if row[0] + row[1] != row[2]] == [] and [row for row in rows if row[3] + row[4] != row[5]] == []


def test_a_number_worked_out_moves_with_the_one_beside_it() -> None:
    """Behind the steps that hold orders and sums: a last number that such a step worked out is a real person's, and it and its first number go
    up or down by one step, the smallest at which nobody has either, between each column's two ends; that two rows came to one number is chance,
    and each row's moves for itself. A first number that stands on two rows is one, and stays one. MUTANTS: each number moved alone; the same
    number moved alike on two rows; a first number of two rows moved on one of them; an end of the column passed."""
    draw = random.Random(9)
    firsts = sorted(draw.sample(range(20000, 200000, 10), 3000))
    lasts = [first + draw.randrange(1, 8) for first in firsts]
    entries = {name: typing.cast("dict[str, object]", inside_text.own_codes_entry([f"{number}" for number in own], None, FLOOR))
               for name, own in (("first", firsts), ("last", lasts))}
    few = {f"{number}" for number in firsts} | {f"{number}" for number in lasts}
    free = [number for number in range(firsts[0] + 1, 199990, 10) if f"{number}" not in few and f"{number + 6}" not in few]
    # ...the twin's rows: a first number that is nobody's, how many follow it, and a last one, some of them real.
    rows = [(last - 3, last) for last in lasts[1:1500] if f"{last - 3}" not in few] + [(lasts[-1] - 1, lasts[-1])]
    rows += [(rows[0][1] - 5, rows[0][1]), (free[0], lasts[2000]), (free[0], free[0] + 6)]
    columns = {"first": [f"{first}" for first, _last in rows], "last": [f"{last}" for _first, last in rows]}
    for tied in ([["first", "last"]], []):
        after = inside_text.own_codes_moved(columns, entries, {}, {}, tied)
        first, last = ([int(cell) for cell in after[name]] if name in after else [int(cell) for cell in columns[name]] for name in ("first", "last"))
        assert not {f"{number}" for number in [*first, *last]} & few
        kept = sum(1 for at in range(len(rows) - 2) if last[at] - first[at] == rows[at][1] - rows[at][0])
        assert kept == len(rows) - 2 if tied else kept < 10, kept
        assert (last[0] != last[-3]) if tied else last[0] == last[-3]
        assert first[-1] == first[-2] == free[0] and last[-1] == free[0] + 6 and last[-2] != rows[-2][1]
        assert min(first) >= firsts[0] and max(last) <= lasts[-1]


def test_a_top_coded_column_is_none_of_them() -> None:
    """What a top code writes stands as written: a column of it is not read for codes, one beside it is. MUTANT: every column of the zone read."""
    own = _given_out("a record's number", 3000)
    cells = [f"{number}" for number in own]
    entry = inside_text.own_codes_entry(cells, None, FLOOR)
    record = {"zones": {inside_text.CODES_ZONE: inside_text.codes_zone_of({name: typing.cast("dict[str, object]", entry) for name in ("a", "b")})}}
    profile = typing.cast("typing.Any", types.SimpleNamespace(columns=tuple(
        types.SimpleNamespace(name=name, missing_by_source=(), computed_from="") for name in ("a", "b"))))
    held = (twinstore.held_column(cells), twinstore.held_column(cells))
    written, codes, unread = generation.codes_moved(profile, record, held, ["a", "b"], {}, frozenset({"b"}))
    assert codes == ("a",) and unread == () and not set(written["a"]) & set(cells) and "b" not in written


def test_postal_codes_of_a_column_named_for_them_stay_in_their_area(tmp_path: pathlib.Path) -> None:
    """One row a patient, 20,001 of them, and `no` answered: a column named for postal codes holds no real one of the region, each made-up one
    is of an area that the region has, about as often as in the table, and the twin passes. Beside it a record's number: of so many patients
    each percentile is somebody's very number, and the report prints none whole. MUTANTS: a column named for a place written as the numbers
    stand, by which one cell in three was a code of ten patients or fewer and the twin was refused; the report's percentiles as they are."""
    draw = random.Random(3)
    codes, record = draw.sample(range(50001, 52999), 900), _given_out("a record's number", 20001)
    home = draw.choices(codes, [1 / (at + 1) ** 0.7 for at in range(900)], k=20001)
    walk = _walked(tmp_path, ["patient_id", "score", "home_zip", "v7"],
                   [[f"P{100000 + 7 * person}", round(draw.gauss(50, 12), 1), f"{home[person]:05}", record[person]] for person in range(20001)])
    made = [row["home_zip"] for row in walk.rows if row["home_zip"]]
    assert not set(made) & {f"{code:05}" for code in home}
    areas, real = collections.Counter(cell[:3] for cell in made), collections.Counter(f"{code:05}"[:3] for code in home)
    assert set(areas) <= set(real) and sum(abs(areas[area] / len(made) - real[area] / 20001) for area in real) < 0.2
    assert walk.report.count(NOTE) == 2 and not {f"{number}" for number in record} & {row["v7"] for row in walk.rows}
    said = _said_of(walk.lines, "v7")
    assert len(said) > 10 and not {number for number in record if number % 100} & said
