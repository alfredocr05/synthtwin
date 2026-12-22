"""The rules-across-rows tables hold what they say, cheaply (lane COVER).

`tests/across_rows_zoo.py` writes eight invented tables whose rules sit
across rows or between columns, and a reader for each rule. This file
holds the module to its word at the suite's size, running no product
command (their twins are read at the owner's table floor, which the
suite does not reach):

* each table rebuilds byte for byte from its seed, and every column a
  table writes is named in its one kind;
* every rule holds on every row of the real table, and reads rows, so a
  break on a twin is the twin's and never the table's;
* EVERY rule goes red on a spoiled copy of its real table, so no reader
  is blind;
* `measure` reads a real file and its twin into break shares, 0 on a
  copy of the real file and above 0 on a spoiled one.
"""

from __future__ import annotations

import pathlib

import pytest

import across_rows_zoo as rows
from health_zoo import csv_bytes

SMALL = 600


def _frame(header: "list[str]", body: "list[list[str]]") -> object:
    import pandas

    return pandas.DataFrame(body, columns=header, dtype=str)


@pytest.mark.parametrize("name", [table.name for table in rows.TABLES])
def test_each_table_rebuilds_from_its_seed_and_names_every_column(name: str) -> None:
    table = rows.table_named(name)
    first = table.build(SMALL, rows.SEED)
    assert csv_bytes(*first) == csv_bytes(*table.build(SMALL, rows.SEED))
    header, body = first
    assert len(body) == SMALL
    assert all(len(row) == len(header) for row in body)
    assert set(table.kinds[name]) == set(header)
    assert set(rows.RULES) == {table.name for table in rows.TABLES}


@pytest.mark.parametrize("name", [table.name for table in rows.TABLES])
def test_every_rule_holds_on_every_row_of_the_real_table(name: str) -> None:
    frame = _frame(*rows.table_named(name).build(SMALL, rows.SEED))
    for rule, reader in rows.RULES[name]:
        broken, read = reader(frame)
        assert read > 0, f"{name}: {rule} reads nothing"
        assert broken == 0, f"{name}: {rule} breaks on {broken} of {read} real rows"


def _spoil(name: str, header: "list[str]", body: "list[list[str]]") -> "dict[str, list[list[str]]]":
    """For each rule of a table, a copy of its rows that breaks that rule on a few rows."""
    at = {column: place for place, column in enumerate(header)}
    copy = lambda: [list(row) for row in body]  # noqa: E731
    spoiled: "dict[str, list[list[str]]]" = {}
    if name == "grouped_lines":
        a = copy()
        a[1][at["primary_flag"]] = "Y" if a[1][at["line_no"]] != "1" else "N"
        spoiled["one primary line a visit"] = a
        b = copy()
        b[0][at["line_no"]] = "7"
        spoiled["lines numbered 1..k"] = b
        c = copy()
        twin_rows = [place for place in range(1, len(c)) if c[place][at["visit_ref"]] == c[place - 1][at["visit_ref"]]]
        c[twin_rows[0]][at["code"]] = c[twin_rows[0] - 1][at["code"]]
        spoiled["no code twice on a visit"] = c
    elif name == "gated_answers":
        a = copy()
        no = next(row for row in a if row[at["smokes"]] == "No")
        no[at["packs_a_day"]] = "1"
        spoiled["follow-up empty after no"] = a
        b = copy()
        yes = next(row for row in b if row[at["smokes"]] == "Yes")
        yes[at["packs_a_day"]] = ""
        spoiled["follow-up filled after yes"] = b
        c = copy()
        yes = next(row for row in c if row[at["smokes"]] == "Yes")
        yes[at["years_smoked"]] = str(int(yes[at["age"]]) + 5)
        spoiled["years smoked within the age"] = c
    elif name == "case_clocks":
        a = copy()
        a[0][at["incision"]], a[0][at["closure"]] = a[0][at["closure"]], a[0][at["incision"]]
        spoiled["clocks in order"] = a
        b = copy()
        b[0][at["case_min"]] = str(int(b[0][at["case_min"]]) + 30)
        spoiled["stored length equals its clocks"] = b
        c = copy()
        c[0][at["late_start_min"]] = str(int(c[0][at["late_start_min"]]) + 30)
        spoiled["stored late start equals its clocks"] = c
        d = copy()
        d[0][at["map_first"]] = str(int(d[0][at["map_highest"]]) + 5)
        spoiled["first and last inside lowest and highest"] = d
        e = copy()
        under = next(row for row in e if int(row[at["minutes_under_65"]]) > 0)
        under[at["minutes_under_65"]] = "0"
        spoiled["minutes under the threshold agree with the lowest"] = e
    elif name == "stay_pointers":
        a = copy()
        pointed = next(row for row in a if row[at["previous_stay_ref"]])
        pointed[at["previous_stay_ref"]] = "S0000001"
        spoiled["previous stay found in the table"] = a
        b = copy()
        pointed = next(row for row in b if row[at["previous_stay_ref"]])
        other = next(row for row in b if row[at["person_ref"]] != pointed[at["person_ref"]])
        pointed[at["previous_stay_ref"]] = other[at["stay_ref"]]
        spoiled["previous stay is the same person's"] = b
    elif name == "mixed_date_spellings":
        a = copy()
        a[0][at["seen_on"]] = "text-0001"
        spoiled["every date in one of its spellings"] = a
    elif name == "nested_sites":
        a = copy()
        a[0][at["site"]] = "SITE9"
        spoiled["one site a clinician"] = a
    elif name == "minute_series":
        a = copy()
        a[1][at["minute_stamp"]], a[2][at["minute_stamp"]] = a[2][at["minute_stamp"]], a[1][at["minute_stamp"]]
        spoiled["one minute between readings in file order"] = a
    elif name == "ordered_slots":
        a = copy()
        full = next(row for row in a if row[at["code_2"]])
        full[at["code_1"]] = ""
        spoiled["slots filled left to right"] = a
        b = copy()
        full = next(row for row in b if row[at["code_2"]])
        full[at["code_2"]] = full[at["code_1"]]
        spoiled["no code twice in a row"] = b
    return spoiled


@pytest.mark.parametrize("name", [table.name for table in rows.TABLES])
def test_every_rule_goes_red_on_a_spoiled_copy(name: str) -> None:
    header, body = rows.table_named(name).build(SMALL, rows.SEED)
    spoiled = _spoil(name, header, body)
    assert set(spoiled) == {rule for rule, _reader in rows.RULES[name]}, f"{name}: a rule has no spoiled copy"
    for rule, reader in rows.RULES[name]:
        broken, _read = reader(_frame(header, spoiled[rule]))
        assert broken > 0, f"{name}: {rule} stays green on a copy spoiled for it"


def test_the_series_follows_itself_and_a_shuffle_does_not() -> None:
    header, body = rows.table_named("minute_series").build(SMALL, rows.SEED)
    real = rows.lag_one_correlation(_frame(header, body))
    assert real is not None and real > 0.6
    at = header.index("saturation")
    values = [row[at] for row in body]
    shuffled = [row[:at] + [values[(place * 7919) % len(values)]] + row[at + 1:] for place, row in enumerate(body)]
    broken = rows.lag_one_correlation(_frame(header, shuffled))
    assert broken is not None and broken < real - 0.4


def test_measure_reads_a_copy_as_whole_and_a_spoiled_twin_as_broken(tmp_path: pathlib.Path) -> None:
    header, body = rows.table_named("ordered_slots").build(SMALL, rows.SEED)
    real = tmp_path / "real.csv"
    copy = tmp_path / "copy.csv"
    spoiled = tmp_path / "spoiled.csv"
    real.write_bytes(csv_bytes(header, body))
    copy.write_bytes(csv_bytes(header, body))
    spoiled.write_bytes(csv_bytes(header, _spoil("ordered_slots", header, body)["slots filled left to right"]))
    assert all(share == {"real": 0.0, "twin": 0.0} for share in rows.measure("ordered_slots", real, copy).values())
    measured = rows.measure("ordered_slots", real, spoiled)
    assert measured["slots filled left to right"]["real"] == 0.0
    assert (measured["slots filled left to right"]["twin"] or 0.0) > 0.0
