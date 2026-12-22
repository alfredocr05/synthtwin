"""Gate file of lane VALUES, item 1: a value published key by key stands on its own key's rows in a twin drawn from the inside record.

THE DEFECT (release 40c's catalogue, kind `omop_cdm`, 20,000 rows on the
shipped route). An OMOP measurement slice names each test twice, as a
concept number and as its code. The description publishes the value column
key by key under the concept (`by_key`: each concept's rows and how many of
them hold a number), and the inside record's keyed zone, which never takes a
key written in figures, keys on the code. The value column was then not moved
with any key: its cells stayed where the description's twin wrote them under
that twin's concepts, while the concept was dealt to follow the drawn code. The
blood-type concept took a number on 84 % of its rows (real 0 %), each
laboratory concept lost its number on 16 to 18 % (real 0 %), 2,836 rows held
both a number and an answer and 2,836 neither, and validate missed every
concept's count of numbers.

THE FIX (`inside_keyed._aliased`, `persons_and_labels`): where the
description's key names exactly the zone key's levels (each level beside one
level of the other on every row, and the reverse), the value column is scoped
and moved with ITS key, from that key's cells as the description's twin wrote
them to that key's cells once the labels are dealt. A zone with no such column
is written as before, with no new entry.

WHAT IT HOLDS, each case red on its mutant (the lane's report lists each run):

* the zone names the value column as moved with the concept (mutant: no alias
  read), and a zone where the value column's key is the zone's own key, or
  names other levels, has no alias entry (mutant: every typed column aliased);
* the twin's steps put each concept's rows and its count of numbers exactly
  where the description's twin wrote them, and every answer on the blood-type
  rows alone, where the reading before this lane did not (the old path is
  run in the case and is measured wrong);
* two columns name the same levels only where the reverse holds too.
"""

from __future__ import annotations

import collections
import json
import pathlib
import random

import pytest

from synthtwin import cli, inside_keyed

TESTS = (
    ("3020630", "2093-3", "8840", 120.0, 300.0),
    ("3003694", "882-1", "0", 0.0, 0.0),
    ("3013682", "2160-0", "8840", 0.5, 1.5),
    ("3004410", "4548-4", "8554", 5.0, 11.0),
    ("3027018", "718-7", "8713", 8.0, 17.0),
)
ANSWERS = ("45884084", "45878583", "45880296")
ROWS = 4000


def _slice(rows: int, seed: int) -> "dict[str, list[str]]":
    """An invented OMOP-like measurement slice: persons of two to nine rows, the test as a concept number and as a
    code, a number for every laboratory test and an answer code for the one non-numeric test, the unit by the test."""
    draw = random.Random(seed)
    table: "dict[str, list[str]]" = {name: [] for name in ("person", "concept", "code", "value", "answer", "unit")}
    person = 0
    while len(table["person"]) < rows:
        person += 1
        for _row in range(draw.randint(2, 9)):
            concept, code, unit, low, high = draw.choice(TESTS)
            table["person"] += [f"P{person:05d}"]
            table["concept"] += [concept]
            table["code"] += [code]
            table["unit"] += [unit]
            table["value"] += [f"{draw.uniform(low, high):.2f}" if unit != "0" else ""]
            table["answer"] += ["" if unit != "0" else draw.choice(ANSWERS)]
    return {name: cells[:rows] for name, cells in table.items()}


def _shuffled(cells: "list[object]", seed: int) -> "list[object]":
    out = list(cells)
    random.Random(seed).shuffle(out)
    return out


def _counts(keys: "list[str]", values: "list[str]") -> "dict[str, tuple[int, int]]":
    """Each key's rows and the rows of them holding a value."""
    rows: "collections.Counter[str]" = collections.Counter()
    held: "collections.Counter[str]" = collections.Counter()
    for key, value in zip(keys, values):
        rows[key] += 1
        held[key] += 1 if value else 0
    return {key: (rows[key], held[key]) for key in rows}


def _drawn(zone: "dict[str, object]", table: "dict[str, list[str]]",
           with_alias: bool) -> "tuple[dict[str, list[str]], list[str], dict[str, list[str]]]":
    """The keyed zone's two steps on a stand-in twin drawn as `generation.generate_inside` hands it over: the concept
    and its values as the description's twin wrote them (block by block), the code, the answer and the unit drawn
    together by the relations zone (one shuffle of their rows), the code as the description's twin wrote it another."""
    stand = {name: list(cells) for name, cells in table.items()}
    order = _shuffled(list(range(len(table["code"]))), 11)
    for name in ("code", "answer", "unit"):
        stand[name] = [table[name][at] for at in order]  # type: ignore[index]
    original = [f"{cell}" for cell in _shuffled(list(table["code"]), 14)]
    strict = list(stand["concept"])
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, original, {"concept": strict} if with_alias else None))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 0))
    return cells, strict, stand


def test_the_value_column_is_moved_with_the_concept() -> None:
    """The zone keys on the code and names the value column as moved with the concept (mutant: `_aliased` reads none)."""
    zone = inside_keyed.build_zone(_slice(ROWS, 1), "person", (), (), {}, {}, {"value": "concept"})
    assert zone is not None
    assert zone["key"] == "code"
    assert zone["scoped"] == ["value"]
    assert inside_keyed.aliases_of(zone) == {"value": "concept"}


def test_a_zone_with_no_other_name_of_its_key_is_written_as_before() -> None:
    """A value typed by the zone's own key, or by a column naming other levels, adds no entry: the zone's bytes are
    those of the reading before this lane (mutant: every typed column aliased)."""
    table = _slice(ROWS, 2)
    own = inside_keyed.build_zone(table, "person", (), (), {}, {}, {"value": "code"})
    assert own is not None and inside_keyed.ALIASES not in own and own["scoped"] == ["value"]
    broken = dict(table)
    broken["concept"] = [cell if at % 97 else "3013682" for at, cell in enumerate(table["concept"])]
    other = inside_keyed.build_zone(broken, "person", (), (), {}, {}, {"value": "concept"})
    assert other is not None and inside_keyed.ALIASES not in other and other["scoped"] == []
    assert "aliases" not in json.dumps(other)


def test_each_concept_keeps_its_rows_and_its_numbers_on_the_twin() -> None:
    """Every concept's rows and its count of numbers stand where the description's twin wrote them, the non-numeric
    concept holds no number and every answer, and code and concept name one test each; the reading before this lane
    (no alias handed over) is measured wrong in the same case (mutant: the alias's move skipped)."""
    table = _slice(ROWS, 3)
    zone = inside_keyed.build_zone(table, "person", (), (), {}, {}, {"value": "concept"})
    assert zone is not None
    cells, strict, stand = _drawn(zone, table, True)
    assert _counts(cells["concept"], cells["value"]) == _counts(strict, stand["value"])
    blood = {row for row, concept in enumerate(cells["concept"]) if concept == "3003694"}
    assert blood and not any(cells["value"][row] for row in blood)
    assert all(bool(cells["answer"][row]) == (row in blood) for row in range(len(cells["answer"])))
    assert len(set(zip(cells["concept"], cells["code"]))) == len(TESTS)
    means = collections.defaultdict(list)
    for concept, value in zip(cells["concept"], cells["value"]):
        if value:
            means[concept] += [float(value)]
    for concept, _code, _unit, low, high in TESTS:
        if concept in means:
            assert low <= sum(means[concept]) / len(means[concept]) <= high, concept
    old, strict_old, stand_old = _drawn(zone, table, False)
    assert _counts(old["concept"], old["value"]) != _counts(strict_old, stand_old["value"])
    assert any(old["value"][row] for row in range(len(old["value"])) if old["concept"][row] == "3003694")


def test_two_columns_name_the_same_levels_only_both_ways() -> None:
    """One-to-one both ways, an empty cell a spelling like any other (mutant: one direction read)."""
    assert inside_keyed._one_to_one(["a", "b", "a", ""], ["1", "2", "1", "9"])
    assert not inside_keyed._one_to_one(["a", "b", "a"], ["1", "1", "1"])
    assert not inside_keyed._one_to_one(["a", "a", "b"], ["1", "2", "2"])
    assert not inside_keyed._one_to_one(["a", "b"], ["1"])


def test_through_the_commands_each_concept_holds_its_own_numbers(tmp_path: pathlib.Path) -> None:
    """The catalogue's OMOP slice at the table floor (20,000 rows) through the commands, the inside record written and
    the twin drawn from it: the blood-type concept holds no number and every answer, each laboratory concept a number on every row, no
    row both or neither, as on the real table (mutant: the generator hands the zone no alias's key)."""
    import csv

    import dataclasses

    import health_zoo as zoo
    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        # The run's own data folder (the zoo makes one in the system's temporary folder), no temporary root refused:
        # the record is written (at the table floor and above) and the twin drawn from it, as on a person's computer.
        return dataclasses.replace(shipped(), temporary=())

    table = zoo.table_named("omop_measurement")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        result = zoo.run_table(table, tmp_path / "omop", zoo.KPI_ROWS, zoo.seed_of(table), small_tables_refused=True)
    assert result["steps"]["generate"]["exit"] == 0, result["steps"]
    report = (tmp_path / "omop" / "omop_measurement-twin-report.txt").read_text(encoding="utf-8")
    assert report.startswith(cli._INSIDE_REPORT_HEAD)
    # The slice's columns by place (`health_zoo_wide.omop_measurement`): the concept third, the number fifth, the
    # answer sixth.
    for name in ("omop_measurement.csv", "omop_measurement-twin.csv"):
        with open(tmp_path / "omop" / name, encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))[1:]
        for row in rows:
            numbered, answered = bool(row[4]), bool(row[5])
            assert numbered != answered, (name, row)
            assert answered == (row[2] == "3003694"), (name, row)
