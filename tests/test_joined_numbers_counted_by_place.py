"""Each number of a cell that holds two is counted among the numbers of its own place (plan P4-D750).

THE DEFECT (version 0.1.0, an invented table of a ward's vital signs). On a
table of several rows a patient, a value the description would publish that
fewer than eleven patients hold costs the column its description
(`profile._counted_in_subjects`). A cell `118/72` was read as its first
number alone, and what the second numbers publish -- their commonest value,
75 -- was looked for among the first ones: 14 rows of 10 patients had a first
number of 75, so the pressures of 1,300 patients were made up whole, 144/46
on average for a real 128/74, one second number in eight above the first.
The other way round, a second number that one patient alone had, published
because it was the commonest, was counted nowhere.

Each test is red on the mutant its docstring names. Every table is invented
here, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import pathlib
import random

import pytest

import test_levels_few_people_hold as pl
import test_multirow_bands as bands
from synthtwin import profile, taxonomy

_FLOOR = 11
_BANDED = taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())


def _ward(mark: str = "/", people: int = 260, rows_each: int = 12, seed: int = 5) -> "dict[str, list[str]]":
    """Pressures of ``people`` patients, ``rows_each`` a patient, each second number following the first; six patients
    of low pressure have a first number of 74 to 76, which is where the others' second numbers are commonest."""
    draw = random.Random(f"ward-{seed}")
    out: "dict[str, list[str]]" = {"patient_key": [], "pressure": []}
    for who in range(people):
        own = draw.gauss(0, 9)
        for _row in range(rows_each):
            high = draw.randint(74, 76) if who < 6 else max(round(126 + own + draw.gauss(0, 9)), 90)
            low = draw.randint(62, 66) if who < 6 else round(75 + 0.4 * (high - 126) + draw.gauss(0, 4))
            out["patient_key"] += [f"{100000 + 7 * who}"]
            out["pressure"] += [f"{high}{mark}{low}"]
    return out


def _described(columns: "dict[str, list[str]]") -> "dict[str, object]":
    """The pressure's description, the patient named as `--person patient_key` names them."""
    settings = taxonomy.Settings(person_columns=("patient_key",))
    document = profile.build_document(pl._pool_table(columns), settings, ["patient_key"], subjects=["patient_key"], top_code=True)  # type: ignore[arg-type]
    return next(block for block in document["columns"] if block["name"] == "pressure")  # type: ignore[index,union-attr,no-any-return]


def _of_place(columns: "dict[str, list[str]]", place: int, value: int, mark: str = "/") -> "tuple[int, int]":
    """How many rows, and of how many patients, have ``value`` at one place of the cell."""
    rows = [row for row in range(len(columns["pressure"])) if columns["pressure"][row].split(mark)[place] == f"{value}"]
    return len(rows), len({columns["patient_key"][row] for row in rows})


@pytest.mark.parametrize("mark", ["/", " / "])
def test_a_common_second_number_that_is_a_rare_first_one_costs_nothing(mark: str) -> None:
    """The commonest second number is one that few patients have as a first number, on eleven rows or more, and that first number is the lowest of the column: the column keeps its description, both places' means as they are, and the rare first numbers are published joined with their neighbours that many patients have.

    MUTANTS: `profile._keys_of` reading the longest run of figures of a joined
    cell, as version 0.1.0 does; joined numbers left out of
    `profile._BANDED_ROLES`: the column is held under both.
    """
    columns = _ward(mark)
    block = _described(columns)
    assert block["role"] == taxonomy.ROLE_JOINED and block["detection_evidence"] == _BANDED
    parts = block["parts"]
    commonest = int(parts[1]["mode"])  # type: ignore[index,call-overload]
    rows, people = _of_place(columns, 0, commonest, mark)
    assert rows >= _FLOOR and 0 < people < _FLOOR, "premise: a rare first number"
    published = profile._published_in(block, True)
    for place in (0, 1):
        real = [float(cell.split(mark)[place]) for cell in columns["pressure"]]
        assert abs(parts[place]["mean"] - sum(real) / len(real)) < 0.1  # type: ignore[index,operator]
        for value in sorted(set(real)):
            rows, people = _of_place(columns, place, int(value), mark)
            assert people >= _FLOOR or rows < _FLOOR or value not in published.places[place], (place, value)


def test_a_second_number_one_patient_alone_has_is_counted_at_its_place() -> None:
    """One patient's second number, the commonest of the column on 90 rows of that patient alone, is a value of one patient: no description publishes it.

    MUTANT: the places of the block left out of `profile._published_in`.
    """
    columns = _ward()
    for _row in range(90):
        columns["patient_key"] += ["999999"]
        columns["pressure"] += ["131/19"]
    for row in range(len(columns["pressure"]) - 90):
        # ...every other second number on fewer rows than that, two places apart.
        high, _low = columns["pressure"][row].split("/")
        columns["pressure"][row] = f"{high}/{44 + row % 45}"
    assert _of_place(columns, 1, 19) == (90, 1)
    block = _described(columns)
    published = profile._published_in(block, True)
    assert all(19.0 not in numbers for numbers in published.places)
    assert "19" not in {f"{word}" for word in published.words}


def test_a_cell_is_counted_at_each_of_its_places_and_a_word_at_none() -> None:
    """What a cell of a joined column is counted as: its numbers, each where it stands and only where that place publishes it; a word, or a cell of one number, as no published number."""
    block = _described(_ward())
    published = profile._published_in(block, True)
    assert published.separator == "/" and len(published.places) == 2
    first, second = (float(part["mode"]) for part in block["parts"])  # type: ignore[attr-defined]
    assert first in published.places[0] and second in published.places[1]
    assert first not in published.numbers and second not in published.numbers
    keys = profile._keys_of(f"{first:.0f}/{second:.0f}", published, {})
    assert keys == (f"j00 {first!r}", f"j01 {second!r}")
    assert first not in published.places[1], "premise: a first number no second number's points name"
    assert f"j01 {first!r}" not in profile._keys_of(f"{second:.0f}/{first:.0f}", published, {})
    assert profile._keys_of("refused", published, {}) == profile._keys_of(f"{first:.0f}", published, {}) == ()
    assert all(profile._plainly(key, published) for key in keys) and not profile._plainly("j07 1.0", published)


def test_the_real_table_and_its_twin_meet_the_description(tmp_path: pathlib.Path) -> None:
    """The whole way: the table of the pressures meets its own description, and so does the twin drawn from it, which writes no first number that six patients alone have, no second number above the first, and both places' means as they are.

    MUTANT: the validator's bands (`profile.build_document`'s ``banded_only``)
    left to columns of one number: the real table misses its description.
    """
    columns = _ward()
    table = tmp_path / "ward.csv"
    bands._write(table, columns)
    assert bands._quiet("profile", f"{table}", "--out-dir", f"{tmp_path}", "--person", "patient_key", "--measurement", "pressure") == 0
    described = tmp_path / "ward-profile.json"
    assert _BANDED in described.read_text(encoding="utf-8")
    assert bands._quiet("validate", f"{described}", "--twin", f"{table}", "--out-dir", f"{tmp_path}", "--replace") == 0
    assert bands._quiet("generate", f"{described}", "--out-dir", f"{tmp_path}") == 0
    assert bands._quiet("validate", f"{described}", "--out-dir", f"{tmp_path}", "--replace") == 0
    with (tmp_path / "ward-twin.csv").open(encoding="utf-8", newline="") as opened:
        twin = [[float(number) for number in row["pressure"].split("/")] for row in csv.DictReader(opened)]
    assert len(twin) == len(columns["pressure"]) and all(high > low for high, low in twin)
    assert not {74.0, 75.0, 76.0} & {high for high, _low in twin}
    for place in (0, 1):
        real = [float(cell.split("/")[place]) for cell in columns["pressure"]]
        assert abs(sum(row[place] for row in twin) / len(twin) - sum(real) / len(real)) < 1.0
