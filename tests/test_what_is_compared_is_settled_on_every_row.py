"""Gate file of plan P4-D780 (version 0.1.1): no first rows, no sample and no cut list settle WHICH columns the last check compares.

THE CLASS. Twice an outside reader found a column put aside because a part of the table had been read: the rows C2 draws (P4-D777) and a
person's first fifty rows (P4-D778). Every other place of the five checks was then read for the same, and three let copies go:
* of the columns that number a person's stays only the first two were read, so whole stays under the third one's numbers were nobody's;
* one stay number on two people's rows, a mother's and her newborn's or a slip, took the whole column out, and every stay with it;
* the first 400 different values said whether a column names persons, so a column whose oldest rows hold other words was compared as a text,
  and its made-up names kept every copied row apart.
A fourth, the first thirty cells that say how a column writes a day, is read from all over the column too.
Every table is invented here, at run time.
"""

from __future__ import annotations

import datetime
import pathlib
import random

import pytest

from synthtwin import twin_checks

import check_tables as made

NUMBERS = ("order_no", "specimen_no", "stay_no")


def _stays(seed: int, mark: str, order: "tuple[str, ...]", copied: "list[list[str]]", shared: int = 0) -> "tuple[list[list[str]], list[list[str]]]":
    """Six hundred patients of two stays of eighteen tests: an order's number for every three rows, a specimen's for every four, a stay's for all
    of its own; the stays of the first patients with the ``copied`` lists; ``shared`` numbers of one patient's stay on a row of another's."""
    draw = random.Random(seed)
    rows: "list[list[str]]" = []
    lists: "list[list[str]]" = []
    for at in range(600):
        for stay in range(2):
            tests = list(copied[at]) if at < len(copied) and not stay else [f"test {draw.randrange(80)}" for _row in range(18)]
            lists += [tests]
            for test in tests:
                numbers = {"order_no": f"{mark}O{700000 + len(rows) // 3}", "specimen_no": f"{mark}S{800000 + len(rows) // 4}",
                           "stay_no": f"{mark}V{900000 + 2 * at + stay}"}
                rows += [[f"{mark}{100000 + at}", *(numbers[name] for name in order), test, str(draw.randrange(20, 90))]]
    place = 1 + order.index("stay_no")
    for at in range(shared):
        rows[36 * (140 + at) + 3][place] = rows[36 * (300 + at) + 3][place]
    return rows, lists


def _judged(folder: pathlib.Path, order: "tuple[str, ...]", copies: int, shared: int = 0) -> twin_checks.Outcome:
    real, lists = _stays(1, "P", order, [], shared)
    twin, _lists = _stays(2, "T", order, lists[100:100 + 2 * copies:2])
    head = ["patient_id", *order, "test", "minute"]
    answers = {"patient_id": "identifier", **{name: "identifier" for name in order}, "test": "no"}
    return made.checked(folder, head, real, twin, answers, person="patient_id")


@pytest.mark.parametrize("order", [("stay_no", "order_no", "specimen_no"), NUMBERS], ids=["first", "third"])
def test_a_stay_is_read_wherever_its_number_stands(tmp_path: pathlib.Path, order: "tuple[str, ...]") -> None:
    """Three real stays of eighteen tests under new numbers. RED for the third column where two are read at most."""
    assert "C3" not in made.failed(_judged(tmp_path, order, 0))
    outcome = _judged(tmp_path, order, 3)
    assert "C3" in made.failed(outcome) and "stays (stay_no)" in made.lines_of(outcome, "C3"), made.lines_of(outcome, "C3")


def test_past_the_most_that_are_read_the_longest_lists_stay(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTANT: the last column goes, whatever it numbers. Of three, two are read here: the stay, the longest list, and the specimen."""
    monkeypatch.setattr(twin_checks, "STAY_COLUMNS_MOST", 2)
    for order in (NUMBERS, ("stay_no", "order_no", "specimen_no"), ("specimen_no", "stay_no", "order_no")):
        said = made.lines_of(_judged(tmp_path, order, 3), "C3")
        assert "stays (stay_no)" in said and "stays (specimen_no)" in said and "stays (order_no)" not in said, order


@pytest.mark.parametrize("shared", [1, 40])
def test_a_stay_number_on_two_people_takes_no_other_stay_out(tmp_path: pathlib.Path, shared: int) -> None:
    """RED where one such number ends the reading of the column: three copied stays passed."""
    order = ("stay_no",)
    assert "C3" not in made.failed(_judged(tmp_path, order, 0, shared))
    assert "C3" in made.failed(_judged(tmp_path, order, 3, shared))


def test_what_numbers_a_stay_and_what_does_not() -> None:
    """A key on two people's rows is a number for each of them; past one key in ten the column numbers no stays, a surgeon's or a bed's for one."""
    keys = [at // 2 for at in range(80)]
    units = [at // 4 for at in range(80)]
    assert twin_checks._numbered([1000 + key for key in keys], units) == keys
    units[1] = 19
    numbers = twin_checks._numbered([1000 + key for key in keys], units)
    assert numbers[0] != numbers[1] and len(set(numbers)) == 41 and numbers[2:] == [key + 1 for key in keys[2:]]
    for at in (3, 5, 7, 9):
        units[at] = 19
    assert twin_checks._numbered([1000 + key for key in keys], units) == []
    assert twin_checks._numbered([twin_checks._MISSING_DIGEST, 7, 7], None) == [-1, 0, 0]


CONTACTS = ["record", "contact", "age", "gender", "ward", "pulse", "pressure", "weight_kilos"]


def _contacts(seed: int, mark: str, family: "list[str]", others: int) -> "list[list[str]]":
    """Three thousand patients of one row with somebody to call; the ``others`` first hold a bed there, as an older system wrote it."""
    draw = random.Random(seed)
    return [[
        f"{mark}{1000000 + at}",
        f"bed {at % 89} corridor {'abcdefgh'[at // 89 % 8]}" if at < others else f"{draw.choice(made.GIVEN)} {draw.choice(family)}",
        str(draw.randrange(18, 90)), draw.choice("FM"), draw.choice(("medicine", "surgery", "heart", "eye")), str(round(draw.gauss(75, 11))),
        str(round(draw.gauss(130, 17))), str(round(draw.gauss(78, 15))),
    ] for at in range(3000)]


def test_a_column_of_names_is_one_whatever_its_first_rows_hold(tmp_path: pathlib.Path) -> None:
    """Forty real rows whole but for the number and the name, which are made up: C1 finds them, for no name is asked to be equal. RED where the
    column is read by its first 400 different values, five hundred beds before two thousand five hundred names."""
    real, twin = _contacts(1, "P", made.FAMILY[:50], 500), _contacts(2, "T", made.FAMILY[50:], 500)
    draw = random.Random(3)
    for at, row in zip(range(1500, 1540), draw.sample(real[600:], 40)):
        twin[at] = [*twin[at][:2], *row[2:]]
    outcome = made.checked(tmp_path, CONTACTS, real, twin, {"record": "identifier", "ward": "no", "gender": "no"}, person="")
    assert outcome.kinds[1] == twin_checks.KIND_IDENTIFIER
    assert "C1" in made.failed(outcome), made.lines_of(outcome, "C1")


def test_a_column_of_days_is_one_whatever_its_first_rows_hold() -> None:
    """`06-NOV-52` after a hundred rows of `not recorded`, one in twenty: days, as where they stand all over the table."""
    draw = random.Random(4)
    days = [(datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randrange(24000))).strftime("%d-%b-%y").upper() for _at in range(1900)]
    for cells in (["not recorded"] * 100 + days, [cell for at in range(100) for cell in ("not recorded", *days[19 * at:19 * at + 19])]):
        column = twin_checks._kind_of(twin_checks.ColumnPlan("born"), cells)
        assert (column.kind, column.written != "") == (twin_checks.KIND_DATE, True)
