"""No telephone number, record number or day typed as a plain number stands in the twin or in its report (plan P4-D747).

A telephone number typed into a column of counts is a number to every reader: no letter in it, no mark. Version 0.1.0
wrote it into the twin. The private record reads such a number by its size alone -- its first figure, a five or a nought,
and noughts -- but the description publishes a column's largest number where eleven rows or more hold it, and all of them can be one
patient's: the twin held it from there on 5 to 111 of 20,000 rows, and the report, which leaves with the twin, printed it
as the end of the ranges it allows. So did the report the exact risk scores of single patients (plan P4-D654).

Here: the finished twin writes each such number by its size, and the report prints none of them.
"""

from __future__ import annotations

import copy
import json
import pathlib
import random
import typing

import pytest

import rare_values_shapes as S
from synthtwin import cli, contract, generation, inside, inside_text, parsing, rendering, twinstore

FLOOR = 11
ROWS = 20_000
Table = dict[str, typing.Any]


def _counts(typed: "list[tuple[str, list[int]]]", numbers: int = 400) -> "tuple[list[str], list[int]]":
    """A column of whole numbers of two and three figures, ten rows a person, and each typed number on one row of each
    person named beside it."""
    cells = [f"{70 + (row * 7) % 60}" for row in range(numbers)]
    persons = [row // 10 for row in range(numbers)]
    for text, holders in typed:
        cells += [text] * len(holders)
        persons += holders
    return cells, persons


# -- which numbers --------------------------------------------------------------------------------------------------


def test_which_numbers_are_read_by_their_size() -> None:
    """A number of seven figures or more that ten people or fewer have, on however many rows. What stays: one that eleven
    people have, one that ends in three noughts, one figure over and over, a missing spelling, a number of six figures.

    Mutants: counted in rows -- the number on thirteen rows of one person stays; the floor one more or one less."""
    cells, persons = _counts([
        ("3195550142", [3] * 13), ("8123407", [*range(10)]), ("5551234", [*range(11)]), ("1250000", [4]), ("9999999", [5]),
        ("7654321", [6]), ("250001", [7])], 4_000)
    found = inside_text.typed_numbers_of_few(cells, ["7654321"], persons, FLOOR)
    assert found == {"3195550142": "3000000000", "8123407": "8500000"}
    assert "3195550142" not in inside_text.typed_numbers_of_few(cells, [], None, FLOOR)
    assert inside_text.typed_numbers_of_few(cells[:4_000], [], persons[:4_000], FLOOR) == {}


def test_every_way_of_writing_it_is_one_number_and_keeps_its_form() -> None:
    """The commas, the point, the exponent, the sign and the noughts before it are the cell's own; a number of ten people in
    one writing and of another ten in a second is shared by twenty. The column holds larger numbers here, one on either
    side of nought.

    Mutant: each writing counted apart -- both go, though twenty people have the number."""
    larger = [("9000000000", [1]), ("-9000000000", [1])]
    ways = {"3195550142": "3500000000", "3,195,550,142": "3,500,000,000", "3195550142.0": "3500000000.0",
            "-3195550142": "-3500000000", "003195550142": "003500000000", "3.195550142e9": "3.500000000e9"}
    cells, persons = _counts([(way, [2]) for way in ways] + larger, 4_000)
    assert inside_text.typed_numbers_of_few(cells, [], persons, FLOOR) == ways
    marked = {"[3195550142]": "[3500000000]", "3195550142.": "3500000000.", "3195550142;": "3500000000;",
              "\"3195550142\"": "\"3500000000\"", "'3195550142": "'3500000000", "~3195550142 ?": "~3500000000 ?",
              "(3195550142)": "(3500000000)", "[3,195,550,142]": "[3,500,000,000]"}
    cells, persons = _counts([(way, [2]) for way in marked] + larger, 4_000)
    assert inside_text.typed_numbers_of_few(cells, [], persons, FLOOR) == marked
    assert inside_text.typed_numbers_moved([*marked], {3195550142.0, -3195550142.0}, False) == [*marked.values()]
    cells, persons = _counts([("3195550142", [*range(10)]), ("3,195,550,142", [*range(10, 20)])], 4_000)
    assert inside_text.typed_numbers_of_few(cells, [], persons, FLOOR) == {}
    cells, persons = [f"{at % 90},{at % 10}" for at in range(400)] + ["3195550142,0", "3.195.550.142", "9000000000"], [*range(403)]
    assert inside_text.typed_numbers_of_few(cells, [], persons, FLOOR, True) == {
        "3195550142,0": "3500000000,0", "3.195.550.142": "3.500.000.000"}


def test_only_among_counts_and_results() -> None:
    """Where more than one cell in twenty has six figures or more a long number is the column's own -- an amount, a count of
    cells --, and there a telephone number is known by its plus alone.

    Mutants: the share not asked -- the amounts of single patients lose their figures; the plus not asked -- the telephone
    number stands."""
    typed = [("1234567", [1]), ("+13195550142", [2])]
    for longer, gone in ((18, {"1234567", "+13195550142"}), (20, {"+13195550142"})):
        cells, persons = _counts(typed + [(f"{200_001 + at}", [at % 40]) for at in range(longer)], 398)
        assert {*inside_text.typed_numbers_of_few(cells, [], persons, FLOOR)} == gone, longer


# -- the finished twin and its report ---------------------------------------------------------------------------------


def test_a_twin_s_cells_are_written_by_size_in_every_writing_and_no_other_is() -> None:
    """A number drawn between two real ones opens with their figures and goes with them; one a tenth away stays.

    One whose size would stand past the largest or the smallest number the description publishes stays inside it.

    Mutants: cells compared as they are written -- `3195550142.0` stays; the numbers near one left -- `3195550117.3` stays;
    the ends not asked -- the largest number of the twin is 3500000000 where the description says 3195550142."""
    cells = ["78", "3195550142", "3195550142.0", "3,195,550,142", "3195550117.3", "2950000000", "319", "3195550", "", "x"]
    assert inside_text.typed_numbers_moved(cells, {3195550142.0}, False) == [
        "78", "3500000000", "3500000000.0", "3,500,000,000", "3500000000.0", "2950000000", "319", "3195550", "", "x"]
    ends = frozenset({3195550142.0, 0.0})
    assert inside_text.typed_numbers_moved(cells, {3195550142.0}, False, ends) == [
        "78", "3000000000", "3000000000.0", "3,000,000,000", "3000000000.0", "2950000000", "319", "3195550", "", "x"]
    assert inside_text.typed_numbers_moved(["-3195550142", "3195550142", "8123407"], {-3195550142.0, 3195550142.0, 8123407.0},
                                           False, frozenset({-3195550142.0, 9e9})) == ["-3000000000", "3500000000", "8500000"]
    assert inside_text.typed_numbers_moved(cells, {8123407.0}, False) is None
    assert inside_text.typed_numbers_moved(cells, set(), False) is None


def test_the_report_prints_no_number_of_few_people() -> None:
    """The end of a range is the number and a half; a percentile is the exact score of one patient. Every other figure of
    the page stands: a date, a count, a version, an average.

    Mutants: only the number itself looked for -- the range's end stays; the long numbers left out -- the score stays."""
    page = ("allowed anywhere from -0.5 to 3195550142.5: inside the range\nthe description says 0.0123456789012345; the twin "
            "holds 0.0121\n1027806 rows, 2024-03-17 14:05:00, version 0.1.1, 45.193827 on average, 3.195550142e+09.\n")
    said = inside_text.numbers_unshown(page, (3195550142.0,), (0.0123456789012345,))
    assert said == ("allowed anywhere from -0.5 to 3000000000.0: inside the range\nthe description says 0.01235; the twin "
                    "holds 0.0121\n1027806 rows, 2024-03-17 14:05:00, version 0.1.1, 45.193827 on average, 3.000000000e+09.\n")
    assert inside_text.numbers_unshown(page, (), ()) == page
    assert inside_text.numbers_unshown("from -3195550142.5 to -7", (-3195550142.0,), ()) == "from -3000000000.0 to -7"
    # ...a count and the figures within a name are nobody's number, whatever they look like.
    for text in ("The twin has 3195550142 row(s) and 7 column(s)", "3195550142 of its cells", "'RESULT_3195550142' was read", "K3195550142"):
        assert inside_text.numbers_unshown(text, (3195550142.0,), ()) == text
    assert inside_text.with_four_figures("2077514.3303 on 20000 rows, -4.5; 81446417.70525639") == (
        "2078000.0 on 20000 rows, -4.5; 81450000.0")
    draw = random.Random(747)
    for _page in range(300):
        numbers = [draw.choice((draw.randrange(10 ** 6, 10 ** 12), draw.uniform(0, 1), draw.uniform(10, 99))) for _each in range(8)]
        few = [float(each) for each in numbers[:4]]
        text = "; ".join(f"{each}" for each in numbers)
        whole, long_ones = (tuple(each for each in few if each >= 1e6), tuple(each for each in few if each < 1e6))
        said = inside_text.numbers_unshown(text, whole, long_ones)
        assert not [each for each in numbers[:4] if f"{each}" in said and len(f"{each}") > 7], text
        assert [each for each in said.split("; ")[4:]] == [f"{each}" for each in numbers[4:]] or any(
            abs(each - other) <= other / 5_000 for each in numbers[4:] for other in few)


# -- the whole way, on an invented ward -------------------------------------------------------------------------------

# Each typed number stands on every row of one patient; the second one of a column on one row of another patient. Where the
# first is the column's largest, the description publishes it, for rows enough hold it (all but `result`).
TYPED = {"falls": ("3195550142", "8123407"), "pulse": ("20220314", "8123409"), "result": ("523456712", "3195550184"),
         "dose": ("3195550177", "4471820"), "charge": ("+13195550155", "+13195550054")}
# ...and what stays: a number twelve patients share, a rounded one, an amount among amounts.
SHARED = "5551234"
ROUNDED = "1250000"
AMOUNT = "1234567.89"


def _ward() -> "tuple[list[str], list[list[str]], Table]":
    """Rows of 1,600 invented patients: falls (0 to 4), a pulse, a result of one decimal, a dose with a decimal comma and a
    charge whose larger half has six figures, with the numbers of `TYPED` in them."""
    draw = random.Random(1747)
    header = ["patient", *TYPED]
    people = [who for who in range(1_600) for _row in range(13)][:ROWS]
    rows = [[f"P{300000 + 7 * who}", f"{min(4, int(draw.expovariate(1)))}", f"{min(190, max(35, draw.gauss(78, 14))):.0f}",
             f"{draw.lognormvariate(1, .5):.1f}", f"{draw.uniform(1, 9):.1f}".replace(".", ","),
             f"{draw.lognormvariate(11.6, .8):.2f}"] for who in people]
    for at, name in enumerate(TYPED, 1):
        for row, who in enumerate(people):
            if who == 20 + at:
                rows[row][at] = TYPED[name][0]
        rows[13 * (40 + at)][at] = TYPED[name][1]
    for each in range(12):
        rows[13 * (60 + each) + 3][2] = SHARED
    for row in range(13):
        rows[13 * 90 + row][3] = ROUNDED
        rows[13 * 91 + row][5] = AMOUNT
    kinds = {name: S.VALUE for name in TYPED}
    return header, rows, {"person": "patient", "declared": ["--person", "patient", "--decimal-comma", "dose"], "kinds": kinds}


@pytest.fixture(scope="module")
def ward(tmp_path_factory: pytest.TempPathFactory) -> Table:
    folder = tmp_path_factory.mktemp("ward")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        found = typing.cast(Table, S.run(folder, _ward()))
        found["record"] = inside.load_record(sorted(S.places(folder).private.glob(f"*{inside.SUFFIX}"))[0])
    found["path"] = f"{folder / 'out' / 'sweep-profile.json'}"
    return found


def _number(cell: str, name: str) -> "float | None":
    return parsing.parse_number(parsing.written_with_a_decimal_comma(cell) if name == "dose" else cell)


def _standing(twin: "typing.Any") -> "set[tuple[str, str]]":
    """The typed numbers, by column, that some cell of a twin holds in any writing, or opens with as many figures as."""
    found: "set[tuple[str, str]]" = set()
    for at, name in enumerate(twin.names):
        for text in TYPED.get(name, ()):
            real = float(text)
            for cell in {*twinstore.column_cells(twin.held_columns[at])}:
                value = _number(cell, name)
                if value is not None and abs(value - real) < real / 100_000:
                    found.add((name, text))
    return found


def _worked_back(page: str) -> "list[str]":
    """The columns whose typed numbers the averages of a report give back to the last three figures: the average times the
    rows, less those of the other patients, is the number as often as its patient has rows."""
    found: "list[str]" = []
    for name, rest in (("falls", .5), ("pulse", 78.), ("result", 1.1), ("dose", 5.)):
        lines = page.split(f"\n'{name}'\n")[1].split("\n'")[0].split("\n")
        at = [row for row, line in enumerate(lines) if line.endswith("(mean)")][0]
        average = float(lines[at + 1].split("says ")[1].split(";")[0])
        other = sum(float(text) for text in TYPED[name][1:])
        if any(abs((average * ROWS - other - rest * ROWS) / rows - float(TYPED[name][0])) < 1_000 for rows in range(1, 30)):
            found += [name]
    return found


def test_the_description_holds_the_number_and_the_record_names_it(ward: Table) -> None:
    """What the rest of this file stands on: rows enough hold the number of one patient, so the description, which stays
    behind, publishes it as the column's largest; the record beside it names it, and holds the figures of no other one.

    Mutants: `cli._inside_long_numbers` not told of the columns -- the zone names none; the people counted in rows -- the
    number of the thirteen rows is not named."""
    assert set(ward["exits"]) <= {0, 3}
    published = [name for name in TYPED if name != "result"]
    largest = {column["name"]: column["percentiles"]["max"] for column in ward["profile"]["columns"] if "percentiles" in column}
    assert {name: largest[name] for name in TYPED} == {**{name: float(TYPED[name][0]) for name in published}, "result": None}
    assert inside_text.typed_columns(ward["record"]["zones"]) == {
        **{name: {float(TYPED[name][0])} for name in published}, "result": set()}
    stored = json.dumps(ward["record"])
    assert not [text for name in TYPED for text in TYPED[name] if (name == "result" or text == TYPED[name][1])
                and text.lstrip("+") in stored]


@pytest.mark.parametrize("beside", ["its record", "a record of version 0.1.0", "no record"])
def test_no_number_of_one_patient_stands_in_a_twin_or_in_its_report(ward: Table, beside: str) -> None:
    """Drawn beside its record, beside one that names nobody's numbers and from the description alone, at two seeds each.

    Mutant: `generation.typed_numbers_moved` answering nothing -- version 0.1.0's twins, as the last test shows."""
    record = copy.deepcopy(ward["record"]) if beside != "no record" else None
    if record is not None and beside != "its record":
        del record["zones"][inside_text.LONG_ZONE]
    loaded = contract.load_profile(ward["path"])
    for seed in range(2):
        twin = S.twin_drawn(ward["path"], record, seed)
        assert not _standing(twin), seed
        page = rendering.report(loaded, twin)
        assert not [text for name in TYPED for text in TYPED[name] if text.lstrip("+") in page], seed
        assert " ".join(generation.TYPED_NUMBERS_NOTE.split()) in " ".join(page.split())
        assert beside != "its record" or not _worked_back(page), seed


def test_the_report_keeps_a_seed_that_looks_like_one_of_them(ward: Table) -> None:
    """The person may type any whole number as the seed, and the report says it twice, once in the line that repeats the
    run: a seed the first draft of 0.1.1 wrote by its size repeats another twin.

    Mutant: the finished page read over instead of its statistics -- `Seed: 3000000000.`"""
    seed = int(TYPED["falls"][0])
    page = rendering.report(contract.load_profile(ward["path"]), S.twin_drawn(ward["path"], ward["record"], seed))
    assert f"{seed}" in page and not [line for line in page.split("\n") if f"{seed}" in line and "eed" not in line]
    assert not [text for name in TYPED for text in TYPED[name] if text.lstrip("+") in page.replace(f"{seed}", "")]


def test_every_other_large_number_stands(ward: Table) -> None:
    """A rounded number, one that twelve patients share and an amount among amounts are results: none is named, and the
    largest of a column's own numbers, where the description publishes it, stands in the twin.

    Mutants: `_ROUNDED` not asked -- 1250000 becomes 1500000; every long cell of a column written by its size -- the
    amounts lose their figures."""
    twin = S.twin_drawn(ward["path"], ward["record"], 0)
    cells = {name: twinstore.column_cells(twin.held_columns[at]) for at, name in enumerate(twin.names)}
    assert sum(len(cell.split(".")[0]) >= 6 for cell in cells["charge"]) > 8_000
    assert len({cell[1:5] for cell in cells["charge"] if len(cell.split(".")[0]) >= 6}) > 2_000
    found = inside_text.typed_numbers_of_few([row[3] for row in ward["real"]], [], None, 1 << 30)
    assert ROUNDED not in found
    people = [int(row[0][1:]) for row in ward["real"]]
    assert SHARED not in inside_text.typed_numbers_of_few([row[2] for row in ward["real"]], [], people, FLOOR)
    assert AMOUNT not in inside_text.typed_numbers_of_few([row[5] for row in ward["real"]], [], people, FLOOR)


def test_the_twin_of_version_0_1_0_held_them(ward: Table, monkeypatch: pytest.MonkeyPatch) -> None:
    """The step taken away, and the twin drawn from the description, which publishes the number: it stands in the twin, and
    the report prints it. (Drawn beside its record, which writes it by its size, the twin holds one of the three.)"""
    monkeypatch.setattr(generation, "typed_numbers_moved", lambda *_given: ({}, ((), (), ())))
    twin = S.twin_drawn(ward["path"], None, 0)
    assert len(_standing(twin)) >= 3
    page = rendering.report(contract.load_profile(ward["path"]), twin)
    assert [text for name in TYPED for text in TYPED[name] if text.lstrip("+") in page]
    # ...and the average gives it back, but where it holds a second long number, shared or rounded.
    assert _worked_back(page) == ["falls", "dose"]


def test_the_command_writes_a_report_without_them(ward: Table) -> None:
    """The files a person takes: the twin and the report `synthtwin generate` wrote for this ward."""
    folder = pathlib.Path(ward["path"]).parent
    written = (folder / "sweep-twin-report.txt").read_text(encoding="utf-8")
    twin = (folder / "sweep-twin.csv").read_text(encoding="utf-8")
    for name in TYPED:
        for text in TYPED[name]:
            assert text.lstrip("+") not in written and text not in twin, (name, text)
