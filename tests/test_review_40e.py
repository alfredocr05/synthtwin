"""Release 40e's outside review: the items fixed in its one fix round, each on the review's own scenario.

The landing merged lanes WBMISS, DATES and VALUES on release 40d. The review (one pass, REJECT) raised thirteen items;
the cases below hold the ones fixed, each red on its mutant (the landing's report lists each run):

- item 1: a birth written with a clock and an offset behind it (`-05:00`), drawn on the first day of the cohort year
  (every age of 90 or more), was written on the last day of the year before -- a year past the cut;
- item 2: a second spelling of the same birth (`same_as`) copied a day written without a clock into a column of stamps
  (every stamp unreadable), and a person whose first spelling was empty on some rows took a second birth there;
- item 3: an age counted at a visit, where every visit falls in one year, was tied to that year instead of the visit,
  so the twin's birth missed the age at its own visit on a quarter of the rows;
- item 9: validate excused every check of a held date column the dates zone wrote but its name, place and role -- its
  presence and missing cells among them -- where only its counts of different values cannot be met;
- items 10 and 11: a total held to the sum of its items took time growing with the square of the rows, and missed
  items written `1.0` or `+1`, or wrote a total without its padding.
"""

from __future__ import annotations

import datetime
import json
import pathlib
import random
import time

import pytest

from synthtwin import cli, inside_bounds, inside_dates, taxonomy, validation

CUT = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


def _zone(columns: "dict[str, list[str]]", person: str, readings: "dict[str, str]",
          held: "dict[str, inside_dates.Reading]") -> "dict[str, object]":
    zone = inside_dates.build_zone(columns, person, readings, tuple(held), True, (), held, {}, 11)
    return json.loads(json.dumps(zone))


def _year(cell: str) -> int:
    return int(cell[:4])


def test_a_cohort_birth_written_with_an_offset_stays_in_the_cohort_year() -> None:
    """Item 1: births all in the 90-and-over cohort, written as stamps with `-05:00`: no twin birth falls before the
    cut year (mutant: the cohort's first day not moved)."""
    rows = 20_000
    stamps = [f"19{20 + row % 10}-06-15T08:00:00-05:00" for row in range(rows)]
    reading = inside_dates.Reading("text", "iso-datetime")
    zone = _zone({"dob": stamps}, "", {}, {"dob": reading})
    births = inside_dates.births_begun(zone, rows, None, 7)
    written = inside_dates.birth_written(births, "dob", ["2030-01-01T08:00:00-05:00"] * rows)
    years = [_year(cell) for cell in written if cell]
    assert len(years) == rows
    assert min(years) == CUT, (min(years), CUT)


def test_a_second_spelling_with_a_clock_reads_and_holds_one_birth_a_person() -> None:
    """Item 2: a birth as a date, then as a stamp; the first empty on alternate rows: every stamp reads as a stamp,
    names the same day as the date where both stand, and each person holds one birth in each column (mutants: the
    copied day written without a clock; a person's rows without the first spelling drawn anew)."""
    persons, each = 1000, 20
    rows = persons * each
    draw = random.Random(5)
    born = [datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randint(0, 20_000)) for _ in range(persons)]
    pid = [f"P{row // each:04d}" for row in range(rows)]
    first = [born[row // each].isoformat() if row % 2 == 0 else "" for row in range(rows)]
    second = [f"{born[row // each].isoformat()}T00:00:00" for row in range(rows)]
    readings = {"dob": inside_dates.Reading("text", "iso-date"), "dob_stamp": inside_dates.Reading("text", "iso-datetime")}
    zone = _zone({"pid": pid, "dob": first, "dob_stamp": second}, "pid", {}, readings)
    entry = zone["births"]["columns"]["dob_stamp"]  # type: ignore[index]
    assert entry["same_as"] == "dob"
    births = inside_dates.births_begun(zone, rows, pid, 7)
    out_first = inside_dates.birth_written(births, "dob", ["2030-01-01" if row % 2 == 0 else "" for row in range(rows)])
    out_second = inside_dates.birth_written(births, "dob_stamp", ["2030-01-01T08:00:00"] * rows)
    unreadable = [cell for cell in out_second if inside_dates.moment_of(cell, readings["dob_stamp"]) is None]
    assert unreadable == []
    by_person: "dict[str, set[str]]" = {}
    for row in range(rows):
        by_person.setdefault(pid[row], set()).add(out_second[row][:10])
        if out_first[row]:
            assert out_first[row] == out_second[row][:10]
    assert all(len(days) == 1 for days in by_person.values())


def test_an_age_at_a_visit_in_one_year_ties_the_birth_to_the_visit() -> None:
    """Item 3: visits all in 2024, the age the whole years to the visit: the zone ties the age to the visit, not to the
    common year, and the twin's birth gives back the twin's age at the twin's visit (mutant: the common year taken
    first)."""
    rows = 20_000
    draw = random.Random(11)
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "visit": [], "age_at_visit": []}
    for row in range(rows):
        born = datetime.date(1930, 1, 1) + datetime.timedelta(days=draw.randint(0, 25_000))
        seen = datetime.date(2024, 1, 1) + datetime.timedelta(days=draw.randint(0, 365))
        table["pid"] += [f"V{row}"]
        table["dob"] += [born.isoformat()]
        table["visit"] += [seen.isoformat()]
        table["age_at_visit"] += [f"{seen.year - born.year - (1 if (seen.month, seen.day) < (born.month, born.day) else 0)}"]
    zone = json.loads(json.dumps(inside_dates.build_zone(
        table, "", {"visit": "iso-date"}, ("pid", "dob"), True, (), {"dob": inside_dates.Reading("text", "iso-date")},
        {}, 11)))
    assert zone["births"]["columns"]["dob"]["age"] == {"column": "age_at_visit", "event": "visit"}


def _check(fact: str, column: str = "dob") -> validation.Check:
    return validation.Check(column=column, fact=fact, subcheck=fact, verdict=validation.MISSED, published="1",
                            achieved="2", citation="", note="")


def test_a_held_column_the_zone_wrote_is_excused_its_distinct_counts_alone() -> None:
    """Item 9: of a column the dates zone wrote, only its counts of different values are excused; its presence, its
    missing cells and its lengths stay MISSED; a column the zone filled otherwise keeps the excusal it had (mutant:
    every fact but the name, place and role excused)."""
    held, written = {"dob", "answers"}, {"dob"}
    for fact in ("identifier.n_distinct", "identifier.n_distinct_folded", "identifier.n_distinct_by_occurrences",
                 "distinct.n_distinct_by_occurrences"):
        assert cli._held_check_excused(_check(fact), held, written)
    for fact in ("universal.n_present", "universal.n_missing", "identifier.max_length", "identifier.layout_forms"):
        assert not cli._held_check_excused(_check(fact), held, written)
    assert cli._held_check_excused(_check("universal.n_present", "answers"), held, written)
    assert not cli._held_check_excused(_check("universal.name"), held, written)


def test_the_sum_hold_grows_with_the_rows_not_their_square() -> None:
    """Item 10: nine items of 0 to 3 beside totals drawn apart from their sums, so most rows stay apart after the totals'
    exchange and the items' exchange works on them all: four times the rows take about four times the time, not
    sixteen (the pre-fix hold: 1.7 s at 2,000 rows, 27.8 s at 8,000), and every row ends as its items' sum (mutant:
    the pre-fix hold)."""
    def timed(rows: int) -> float:
        draw = random.Random(rows)
        items = [[f"{draw.randint(0, 3)}" for _ in range(rows)] for _ in range(9)]
        totals = [f"{draw.randint(0, 27)}" for _ in range(rows)]
        started = time.perf_counter()
        out, parts, _written = inside_bounds._sums_held(totals, items, [True] * 9)
        spent = time.perf_counter() - started
        assert all(int(out[row]) == sum(int(part[row]) for part in parts) for row in range(rows))
        return spent
    small = min(timed(2000) for _ in range(2))
    large = timed(8000)
    assert large < 8 * small + 0.05, (small, large)


def test_a_total_written_with_a_point_or_padding_is_held_in_its_own_form() -> None:
    """Item 11: items and totals written `1.0`, `+1` or `004` are read as the whole numbers they are, and a total
    written anew keeps the column's form (mutant: the repair's reader back to plain figures alone)."""
    total = ["4.0", "5.0", "3.0"]
    items = [["1.0", "2.0", "1.0"], ["2.0", "2.0", "2.0"]]
    out, _parts, written = inside_bounds._sums_held(total, items, [True, True])
    assert [float(cell) for cell in out] == [3.0, 4.0, 3.0] and all(cell.endswith(".0") for cell in out)
    padded = ["009", "004"]
    out, _parts, written = inside_bounds._sums_held(padded, [["001", "002"], ["001", "000"]], [False, False])
    assert out == ["002", "002"] and written == 2
    signed = ["+4", "+5"]
    out, _parts, _written = inside_bounds._sums_held(signed, [["+1", "+2"], ["+3", "+2"]], [True, True])
    assert sorted(out) == ["+4", "+4"] or [int(cell) for cell in out] == [4, 4]


def test_an_ordinary_date_column_keeps_its_month_only_cells_as_dates(tmp_path: pathlib.Path) -> None:
    """Item 6: a date column of 19,800 ISO dates and 200 dates known to the month (`03/2020`), through the commands at
    the floor with the record written: its twin holds month-only dates where the description's twin held stand-ins,
    a mixed-format reader parses every cell, and validate ends with 0 (mutant: an ordinary date column the dates zone
    wrote passed over by the month-only step)."""
    import os

    import pandas

    from synthtwin import inside, installation, results

    draw = random.Random(3)
    lines = ["pid,seen,ward"]
    for row in range(20_000):
        person = row // 4
        day = datetime.date(2019, 1, 1) + datetime.timedelta(days=draw.randint(0, 1500))
        cell = f"{draw.randint(1, 12):02d}/{draw.randint(2019, 2022)}" if row % 100 == 0 else day.isoformat()
        lines += [f"P{person:05d},{cell},{draw.choice('abc')}"]
    (tmp_path / "t.csv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    private = tmp_path / "installation" / "synthtwin" / "inside"
    here = os.getcwd()
    os.chdir(tmp_path)
    try:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(inside, "default_places",
                          lambda: inside.Places(private, (), (), installation.system_name(), ()))
            screen: "list[tuple[str, str]]" = []
            found = cli.run(["twin", "t.csv", "--out-dir", ".", "--person", "pid"], screen=screen, ask=None,
                            small_tables_refused=True)
    finally:
        os.chdir(here)
    said = "".join(text for _stream, text in screen)
    assert found.verdict == results.NO_MISS, said
    twin = pandas.read_csv(tmp_path / "t-twin.csv", dtype=str, keep_default_na=False)
    cells = list(twin["seen"])
    month_only = [cell for cell in cells if len(cell) == 7 and cell[2] == "/"]
    assert not [cell for cell in cells if cell.startswith("text-")]
    assert len(month_only) == 200
    parsed = pandas.to_datetime(twin["seen"], format="mixed")
    assert int(parsed.isna().sum()) == 0


def _sum_table(rows: int, apart_off_the_ties: bool) -> str:
    draw = random.Random(9)
    lines = ["pid,a,b,total,ward"]
    for row in range(rows):
        a, b = draw.randint(1, 7), draw.randint(1, 11)
        extra = 1 if apart_off_the_ties and row % 4 != 0 else 0
        lines += [f"P{row // 4:05d},{a},{b},{a + b + extra},{draw.choice('xyz')}"]
    return "\n".join(lines) + "\n"


def test_a_total_apart_from_its_sum_off_the_ties_rows_is_no_rule() -> None:
    """Item 7, the zone's own check: a rule found on the ties' rows stands only where every row of the table holds it
    (mutant: the rules kept as found)."""
    zone: "dict[str, object]" = {"version": inside_bounds.VERSION, "order": ["a", "b", "total"], "orders": [],
                                 "cuts": [], inside_bounds.SUM_KEY: [{"total": "total", "items": ["a", "b"]}]}
    rows = 2000
    a = [f"{1 + row % 7}" for row in range(rows)]
    b = [f"{1 + row % 11}" for row in range(rows)]
    good = {"a": a, "b": b, "total": [f"{int(x) + int(y)}" for x, y in zip(a, b)]}
    bad = dict(good, total=[f"{int(x) + int(y) + (row % 5 != 0)}" for row, (x, y) in enumerate(zip(a, b))])

    def stands(table: "dict[str, list[str]]") -> bool:
        check = inside_bounds.sum_check_begun(table["total"], rows)
        for item in ("a", "b"):
            inside_bounds.sum_check_item(check, table[item])
        return inside_bounds.sum_check_stands(check)

    assert stands(good) and not stands(bad)
    assert inside_bounds.sums_dropped(zone, []) is zone
    assert inside_bounds.SUM_KEY not in inside_bounds.sums_dropped(zone, ["total"])


def test_through_the_commands_a_total_apart_off_the_ties_rows_is_not_imposed(tmp_path: pathlib.Path) -> None:
    """Item 7 through the commands, the ties' rows a quarter of the table (the cap lowered as a test device): a total
    equal to its items' sum on the ties' rows alone writes no sum rule into the record; one equal on every row does
    (mutant: the record's rules not read again on every row)."""
    import os

    from synthtwin import inside, installation

    found_rules: "dict[bool, object]" = {}
    for apart in (False, True):
        folder = tmp_path / f"apart-{apart}"
        folder.mkdir()
        (folder / "t.csv").write_text(_sum_table(20_000, apart), encoding="utf-8", newline="\n")
        private = folder / "installation" / "synthtwin" / "inside"
        here = os.getcwd()
        os.chdir(folder)
        try:
            with pytest.MonkeyPatch.context() as patch:
                patch.setattr(inside, "default_places",
                              lambda: inside.Places(private, (), (), installation.system_name(), ()))
                patch.setattr(inside_dates, "TIE_ROWS", 5000)
                screen: "list[tuple[str, str]]" = []
                cli.run(["profile", "t.csv", "--person", "pid"], screen=screen, ask=None, small_tables_refused=True)
        finally:
            os.chdir(here)
        [record_path] = sorted(private.glob(f"*{inside.SUFFIX}"))
        record = inside.load_record(record_path)
        zones = record["zones"]
        bounds = zones["bounds"] if isinstance(zones, dict) and "bounds" in zones else {}
        found_rules[apart] = inside_bounds.sum_rules(bounds) if bounds else []
    assert found_rules[False] == [("total", ["a", "b"])]
    assert found_rules[True] == []
