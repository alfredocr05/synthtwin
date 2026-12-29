"""Gate file of plan P4-D759 (version 0.1.1): the last check looks for a record number's long numbers among its words.

THE FAULT. In a column of words held as record numbers (addresses with their postal code, implants with their lot) the
check compared each cell whole. A twin that made up the street and wrote the real postal code behind it passed all five
checks: 22,681 of 27,216 invented addresses held a real code that eleven people or more share, and Safe Harbor lets out
three figures of one. The writer was repaired (plan P4-D758); this is the second lock.

WHAT IT HOLDS (each red without the condition it names; the breaks are written in the lane's report):
* one twin cell with such a number refuses the twin, whoever shares it: a postal code, one with its last four behind it,
  a lot behind another letter, a latitude; the line names the column, the cells and what to do;
* it is asked of every column answered an identifier, and of every one the description holds as record numbers whatever
  was answered; not of a remark, whose `25000 units` is a dose; where no description is there the line says so;
* a column of keys, and a number behind a point beside one word alone, are left to the rules they have;
* a twin made from the description alone may meet one as often as chance does, and only where its report says so;
* the check reads a number as the writer does.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random
import typing

import pytest

from synthtwin import inside_text, twin_checks

PEOPLE = 400
VISITS = 5
STREETS = ("MEADOW", "ORCHARD", "WILLOW", "QUARRY", "BRAMBLE", "HOLLOW", "THISTLE", "PADDOCK")
TOWNS = ("BRIARFORD", "WRENWICK", "STONEDALE", "HOLMHURST", "KESTMERE", "TAMBY")
MADE_UP = ("YOGURT", "CUSP", "TUB", "IGUANA", "GONG", "VIM", "WALNUT", "QUAY", "TACK", "ACACIA")
HEAD = ["patient_key", "ward", "pulse", "told"]
SAID = "twin cells hold a long number that stands among the words of a real cell"
UNKNOWN = "without the table's description"
Told = typing.Callable[[random.Random, int], str]


def _codes(seed: int, many: int, width: int = 5) -> "list[str]":
    draw = random.Random(seed)
    return sorted({f"{draw.randrange(10 ** (width - 1), 10 ** width)}" for _each in range(many)})


REAL_CODES = _codes(1, 12)
NEW_CODES = [code for code in _codes(2, 400) if code not in REAL_CODES]


def _address(draw: random.Random, code: str) -> str:
    return f"{draw.randrange(1, 9999)} {draw.choice(STREETS)} LANE, {draw.choice(TOWNS)} {code}"


def _made_up(draw: random.Random, code: str) -> str:
    return f"{draw.randrange(1, 9999)} {draw.choice(MADE_UP)} {draw.choice(MADE_UP)}, {draw.choice(MADE_UP)} {code}"


def _real_address(draw: random.Random, person: int) -> str:
    return _address(draw, REAL_CODES[person % len(REAL_CODES)])


def _written(path: pathlib.Path, told: Told, seed: int, key: str) -> str:
    """A table of `PEOPLE` people, `VISITS` rows each, whose last column is ``told`` of the draw and the person."""
    draw = random.Random(seed)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(HEAD)
        for person in range(PEOPLE):
            for _visit in range(VISITS):
                writer.writerow([f"{key}{person:05d}", draw.choice(("North", "South")), f"{draw.gauss(78, 9):.0f}", told(draw, person)])
    return f"{path}"


def _described(folder: pathlib.Path, role: str) -> str:
    """A description beside the table that holds its last column in ``role``."""
    roles = {"patient_key": "identifier", "ward": "binary", "pulse": "count", "told": role}
    path = folder / "t-profile.json"
    path.write_text(json.dumps({"columns": [{"name": name, "role": roles[name]} for name in HEAD]}), encoding="utf-8", newline="\n")
    return f"{path}"


def _reported(folder: pathlib.Path, drawn: str) -> None:
    """The report beside the twin, whose head names the columns drawn from the inside record."""
    text = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD, ALREADY IN THIS FOLDER.\n"
    text += f"These {len(drawn.split(', '))} column(s) were drawn from it: {drawn}.\nThe rest was made from the description.\n"
    (folder / "t-twin-report.txt").write_text(text, encoding="utf-8", newline="\n")


def _c4(folder: pathlib.Path, real: Told, twin: Told, role: str = "identifier", answered: bool = True) -> "tuple[bool, str]":
    """Whether C4 passes a twin, and its lines about the last column; ``role`` '' for no description."""
    outcome = twin_checks.run_checks(
        _written(folder / "t.csv", real, 1, "P"), _written(folder / "t-twin.csv", twin, 2, "T"), person="patient_key",
        identifiers=("told",) if answered else (), description=_described(folder, role) if role else "", small_tables_refused=False,
    )
    check = {each.code: each for each in outcome.checks}["C4"]
    return check.passed, " ".join(line for line in check.lines if "told" in line and (SAID in line or UNKNOWN in line))


def test_a_postal_code_many_people_share_refuses_the_twin(tmp_path: pathlib.Path) -> None:
    """The street and the town are made up, the postal code is a real one: refused, with the column, the cells and what to do."""
    passed, said = _c4(tmp_path, _real_address, lambda draw, person: _made_up(draw, REAL_CODES[person % len(REAL_CODES)]))
    assert not passed
    assert f"Identifier column told: {PEOPLE * VISITS} {SAID}" in said and f"({len(REAL_CODES)} different ones)" in said
    assert "None is allowed, however many people share it. Describe the table again" in said
    assert not any(code in said for code in REAL_CODES), "a line shows counts, never a number of the table"


def test_made_up_postal_codes_pass(tmp_path: pathlib.Path) -> None:
    passed, said = _c4(tmp_path, _real_address, lambda draw, person: _made_up(draw, draw.choice(NEW_CODES)))
    assert passed and said.startswith(f"Identifier column told: 0 {SAID}") and "None is allowed" not in said


ONE_CELL = {
    "a postal code": (_real_address, f"7 GONG TUB, VIM {REAL_CODES[0]}"),
    "its last four behind it": (_real_address, f"7 GONG TUB, VIM {REAL_CODES[0]}-4009"),
    "a lot behind another letter": (lambda draw, person: f"SCREW COATED LOT A{REAL_CODES[person % 12]}7", f"GONG TUB LOT K{REAL_CODES[0]}7"),
    "a lot and one word": (lambda draw, person: f"SCREW {REAL_CODES[person % 12]}7", f"GONG {REAL_CODES[0]}7"),
    "a latitude": (lambda draw, person: f"HOME STANDS AT 41.{REAL_CODES[person % 12]} -91.{REAL_CODES[person % 7]}", f"GONG TUB VIM 41.{REAL_CODES[0]}, 12.777"),
    "a short latitude": (lambda draw, person: f"HOME STANDS AT 41.{REAL_CODES[person % 12][:3]}", f"GONG TUB VIM -41.{REAL_CODES[0][:3]}"),
}


@pytest.mark.parametrize("case", sorted(ONE_CELL))
def test_one_cell_is_enough(tmp_path: pathlib.Path, case: str) -> None:
    """Of 2,000 twin cells one holds a real number among made-up words: refused; without that cell the same twin passes."""
    real, cell = ONE_CELL[case]
    left = [cell]
    passed, said = _c4(tmp_path, real, lambda draw, person: left.pop() if left else _made_up(draw, draw.choice(NEW_CODES)))
    assert not passed and f"told: 1 {SAID}" in said and "(1 different ones)" in said
    assert _c4(tmp_path, real, lambda draw, person: _made_up(draw, draw.choice(NEW_CODES)))[0]


def test_a_column_described_as_record_numbers_is_read_whatever_was_answered(tmp_path: pathlib.Path) -> None:
    """Addresses answered `keep`: the check reads a text, the description holds record numbers, and the writer writes them so."""
    faulty = _c4(tmp_path, _real_address, lambda draw, person: _made_up(draw, REAL_CODES[person % len(REAL_CODES)]), answered=False)
    assert not faulty[0] and f"told: {PEOPLE * VISITS} {SAID}" in faulty[1]
    assert _c4(tmp_path, _real_address, lambda draw, person: _made_up(draw, draw.choice(NEW_CODES)), answered=False)[0]


def _remark(draw: random.Random, person: int) -> str:
    return f"Gave 25000 units over {draw.randrange(1, 90000)} minutes and {draw.randrange(1, 9000)} seconds, no wound"


def test_a_dose_in_a_remark_is_no_record_number(tmp_path: pathlib.Path) -> None:
    """Remarks nearly each its own read as record numbers by this check's own eye; the description holds them as free text."""
    passed, said = _c4(tmp_path, _remark, _remark, role="free_text", answered=False)
    assert passed and not said


def test_without_a_description_the_line_says_what_was_not_looked_for(tmp_path: pathlib.Path) -> None:
    """Nobody answered about the column and no description is there: the twin was not searched, and the line says so."""
    told = _c4(tmp_path, _remark, _remark, role="", answered=False)[1]
    assert UNKNOWN in told and "column(s) told were held" in told and SAID not in told
    assert not _c4(tmp_path, lambda draw, person: "slept well, no pain", lambda draw, person: "slept well, no pain", role="", answered=False)[1]
    faulty = _c4(tmp_path, _real_address, lambda draw, person: _made_up(draw, REAL_CODES[0]), role="")
    assert not faulty[0] and SAID in faulty[1] and UNKNOWN not in faulty[1], "a column answered an identifier is read without one"


def test_a_description_of_another_table_counts_as_none(tmp_path: pathlib.Path) -> None:
    described = _described(tmp_path, "identifier")
    assert twin_checks._held_as_numbers(described, HEAD) == frozenset(("patient_key", "told"))
    assert twin_checks._held_as_numbers(described, [*HEAD, "other"]) is None
    assert twin_checks._held_as_numbers("", HEAD) is None and twin_checks._held_as_numbers(f"{tmp_path / 'no.json'}", HEAD) is None


@pytest.mark.parametrize("real, twin", [
    (lambda draw, person: f"{REAL_CODES[person % 12]}-{person:04d}", lambda draw, person: f"{REAL_CODES[person % 12]}-{person + 5000:04d}"),
    (lambda draw, person: f"942 87155 {person:05d}", lambda draw, person: f"942 87155 {person + 50000:05d}"),
], ids=["a key", "a key with spaces"])
def test_keys_are_left_to_their_own_rules(tmp_path: pathlib.Path, real: Told, twin: Told) -> None:
    passed, said = _c4(tmp_path, real, twin)
    assert passed and not said


def test_a_number_behind_a_point_beside_one_word_is_a_keys(tmp_path: pathlib.Path) -> None:
    """`OAK 40.751`: the writer draws such a key figure by figure, and a tenth of all the numbers there are is real."""
    def plot(draw: random.Random, person: int) -> str:
        return f"{draw.choice(STREETS)} {draw.randrange(10, 30)}.{draw.randrange(1000):03d}"

    passed, said = _c4(tmp_path, plot, lambda draw, person: "GONG " + plot(draw, person).split()[1])
    assert passed and not said


# ...codes of its own on every row, a third of all there are.
def _own(draw: random.Random, person: int) -> str:
    return _address(draw, f"{draw.randrange(10000, 15000)}")


def _drawn_at_random(draw: random.Random, person: int) -> str:
    return _made_up(draw, f"{draw.randrange(10000, 15000)}")


def test_a_twin_of_the_description_alone_may_meet_what_chance_makes(tmp_path: pathlib.Path) -> None:
    """Its numbers are drawn at random, and one in three is a real one. Allowed where the report says the column was made so."""
    _reported(tmp_path, "ward, pulse")
    passed, said = _c4(tmp_path, _own, _drawn_at_random)
    assert passed and "made from the description alone" in said and f"told: 0 {SAID}" not in said
    _reported(tmp_path, "ward, told, pulse")
    assert not _c4(tmp_path, _own, _drawn_at_random)[0], "a column drawn from the record holds none by construction"
    (tmp_path / "t-twin-report.txt").unlink()
    assert not _c4(tmp_path, _own, _drawn_at_random)[0], "no report says how the column was made"


@pytest.mark.parametrize("one_in", [1, 10], ids=["every cell", "one cell in ten"])
@pytest.mark.parametrize("codes", [_codes(5, 80), [f"{each}" for each in range(10000, 10080)]], ids=["codes far apart", "codes side by side"])
def test_a_copied_number_is_not_chance(tmp_path: pathlib.Path, codes: "list[str]", one_in: int) -> None:
    """Real codes on every cell, or on a tenth, beside others drawn at random: refused though the report says `made alone`.

    Codes that follow one another are each other's neighbours: read of the copied ones, chance would answer for all of them."""
    _reported(tmp_path, "ward, pulse")

    def real(draw: random.Random, person: int) -> str:
        return _address(draw, codes[person % len(codes)])

    def twin(draw: random.Random, person: int) -> str:
        return _made_up(draw, codes[person % len(codes)] if draw.randrange(one_in) == 0 else f"{draw.randrange(10000, 100000)}")

    passed, said = _c4(tmp_path, real, twin)
    assert not passed and "Describe the table again" in said


def test_a_few_real_numbers_in_many_cells_are_not_chance(tmp_path: pathlib.Path) -> None:
    """Thirty real codes are no more different ones than chance makes here, but each stands in twenty cells and a made-up one in one or two: refused though the report says `made alone`."""
    _reported(tmp_path, "ward, pulse")
    common = [f"{each}" for each in range(10007, 15000, 167)]

    def real(draw: random.Random, person: int) -> str:
        return _address(draw, common[person % len(common)]) if person % 2 else _own(draw, person)

    def twin(draw: random.Random, person: int) -> str:
        return _made_up(draw, draw.choice(common)) if draw.randrange(3) == 0 else _drawn_at_random(draw, person)

    passed, said = _c4(tmp_path, real, twin)
    different, allowed = (int(said.partition(before)[2].split()[0].strip(",;")) for before in (f"{SAID}, such as a postal code, a lot, a serial number or a latitude (", "allowed up to "))
    assert not passed and "Describe the table again" in said and different <= allowed, "the number of different ones alone lets it pass"
    assert "None is allowed" not in said, "the line says one thing of what is allowed"
    assert _c4(tmp_path, real, _drawn_at_random)[0]


def test_many_real_numbers_in_one_cell_each_are_not_chance(tmp_path: pathlib.Path) -> None:
    """Forty people's own codes, each in one cell, beside made-up ones in fifty cells each: no more cells than chance gives, but more different ones."""
    _reported(tmp_path, "ward, pulse")
    own = [f"{each}" for each in range(10003, 15000, 12)]
    made = [code for code in (f"{each}" for each in range(10009, 15000, 125)) if code not in own]
    left = own[:40]
    passed, said = _c4(tmp_path, lambda draw, person: _address(draw, own[person]), lambda draw, person: _made_up(draw, left.pop() if left else draw.choice(made)))
    most = int(said.partition("allowed up to ")[2].partition(", in ")[2].split()[0])
    assert not passed and f"told: 40 {SAID}" in said and 40 <= most, "the number of cells alone lets it pass"


PARTS = ("93171", "93171-4009", "A942871", "942871B", "40.75113", "-73.99002", "0.125", "1.2.3", "192.0.2.12", "12345.678", "MEADOW", "LANE,",
         "O'NEILL", "(01)12345678901234", "20310314", "2031-03-14", "7", "12345.", ".12345", "55555.55", "x1x22222x3.3333x", "99999.999.99999",
         "8.12345.9", "10:15:30", "+40.751", "1,234,567", "5.1234/6.12345")


def test_the_check_reads_a_number_as_the_writer_does() -> None:
    draw = random.Random(3)
    for _each in range(20000):
        text = " ".join(draw.choice(PARTS) if draw.random() < 0.7 else "".join(draw.choice("0123456789..-aZ ,") for _at in range(draw.randint(1, 14)))
                        for _part in range(draw.randint(1, 5)))
        mine = twin_checks._long_numbers_in(text)
        assert [each for each in mine if "." in each] == inside_text._fractions_in(text), text
        opened = inside_text._openings([text], [0])
        assert all(f"{len(each)}" in opened and each[0] in opened[f"{len(each)}"] for each in mine if "." not in each), text


def test_what_the_writer_makes_passes(tmp_path: pathlib.Path) -> None:
    """The two locks agree: a twin column written from the record of real addresses holds none of their codes."""
    draw = random.Random(4)
    real = [_real_address(draw, row // VISITS) for row in range(PEOPLE * VISITS)]
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], [row // VISITS for row in range(len(real))], 11, None, True, True)
    assert entry is not None
    made = inside_text.write_column(inside_text.zone_of({"told": entry}), "told", ["x" * len(cell) + f"{row}" for row, cell in enumerate(real)], 5)
    assert made is not None
    held = twin_checks._runs_held(real)
    assert len(held) == len(REAL_CODES) and twin_checks._runs_met(real, held)[0] == len(real)
    assert twin_checks._runs_met(made, held) == (0, 0, 0.0, 0) and any(twin_checks._long_numbers_in(cell) for cell in made)


@pytest.mark.parametrize("space", ["  ", "\t", "\n", "\r\n", "\u00a0", "\u2009"])
def test_a_serial_number_is_read_whatever_space_parts_the_words(space: str) -> None:
    """`Implant<tab>standard<tab>screw<tab>A94287150` held no number for the check, and the twin could keep every one (plan P4-D770).
    MUTANT: a plain space asked of the cell first."""
    plain = [f"Implant standard screw A{94287150 + at}" for at in range(40)]
    told = [cell.replace(" ", space) for cell in plain]
    held = twin_checks._runs_held(told)
    assert held == twin_checks._runs_held(plain) and len(held) == 40
    assert twin_checks._runs_met([cell.replace("Implant", "Device") for cell in told], held)[:2] == (40, 40)
