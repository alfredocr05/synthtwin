"""Gate file of lane CAT-B: a date column's hole spellings stand in its drawn twin where the description's twin wrote them.

The dates zone writes a date on exactly the rows the description's twin holds one (lane IN-2b), reading that twin's
cells (`months`) as the zone reads the column. A spelling the description counts absent by its source -- an open end
`9999-12-31`, a placeholder `1900-01-01` -- reads as a date, so its rows were taken as dated and given a made-up date:
measured on the health data zoo's open-ended dates at 20,000 rows on release 36 (the shipped route), the open end held
by 7,922 real rows came back on 1,583, and validate missed the column's presence, its hole count and its offsets, and
the analyst's share of open ends (0.396 real, 0.079 twin). AND THE ZONE ITSELF READ THE HOLE AS A DATE: built on the
real cells, the column's calendar held December 9999 with two in five of its dates, so with the rows fixed (this
file's first fix, measured on the same table) 4,784 twin dates were made up in December 9999 -- 957 of them on the
31st, written exactly as the hole, the rest `9999-12-03` and the like -- and validate excused their ladder and tails
as lying inside the real months.

WHAT IT HOLDS (each clause red on its mutant):

* With the column's hole spellings named (`holes`), every row where the description's twin wrote the hole keeps it,
  and every other row of that twin's dates holds a date of the column (mutant: `_holes_unread` hands the cells back
  unread, as release 36 had them).
* The same through `write_dates_held`, the generate step's writer (mutant: its `holes` not read).
* Without `holes` the writer is as before: the hole rows take made-up dates (the old reading, kept for callers that
  name none).
* The zone is built on the column with its published holes blank (`holes_blanked`, called by the record's writer
  with `cli._holes_published` of the column's block), so its calendar holds no year of them (mutants: nothing
  blanked; the block's holes not read).
* The ties' second dealing (`tied_again`) reads a hole as no date, so no hole's gap reaches another row and every
  hole stays (mutant: the holes not read there).
"""

from __future__ import annotations

import datetime
import random

from synthtwin import cli, inside_dates, twinstore

ROWS = 4000
HOLE = "9999-12-31"


def _table() -> "tuple[dict[str, list[str]], list[str]]":
    draw = random.Random(11)
    starts: "list[str]" = []
    ends: "list[str]" = []
    for _row in range(ROWS):
        start = datetime.date(2023, 1, 1) + datetime.timedelta(days=draw.randint(0, 700))
        starts += [start.isoformat()]
        ends += [HOLE if draw.random() < 0.4 else (start + datetime.timedelta(days=draw.randint(1, 900))).isoformat()]
    # The zone is built on the column as the description reads it, its hole blank.
    read = {"eff_start": starts, "eff_end": ["" if cell == HOLE else cell for cell in ends]}
    return read, ends


def _dated(cells: "list[str]") -> int:
    return sum(1 for cell in cells if cell and cell != HOLE)


def test_the_hole_stands_where_the_description_s_twin_wrote_it() -> None:
    read, ends = _table()
    zone = inside_dates.build_zone(read)
    months = {"eff_start": read["eff_start"], "eff_end": ends}
    twin = inside_dates.write_dates(zone, ROWS, seed=3, months=months, holes={"eff_end": (HOLE,)})
    holes = [row for row in range(ROWS) if ends[row] == HOLE]
    assert len(holes) > 1000
    assert all(twin["eff_end"][row] == HOLE for row in holes)
    assert _dated(twin["eff_end"]) == ROWS - len(holes)
    assert all(twin["eff_end"][row] not in ("", HOLE) for row in range(ROWS) if ends[row] != HOLE)


def test_the_generate_step_s_writer_reads_the_holes_too() -> None:
    read, ends = _table()
    zone = inside_dates.build_zone(read)
    months = {"eff_start": read["eff_start"], "eff_end": ends}
    held = inside_dates.write_dates_held(zone, ROWS, seed=3, months=months, holes={"eff_end": (HOLE,)})
    cells = twinstore.column_cells(held["eff_end"])
    assert sum(1 for cell in cells if cell == HOLE) == sum(1 for cell in ends if cell == HOLE)


def test_without_holes_the_writer_reads_the_cells_as_before() -> None:
    read, ends = _table()
    zone = inside_dates.build_zone(read)
    months = {"eff_start": read["eff_start"], "eff_end": ends}
    twin = inside_dates.write_dates(zone, ROWS, seed=3, months=months)
    assert sum(1 for cell in twin["eff_end"] if cell == HOLE) < sum(1 for cell in ends if cell == HOLE) // 2


def test_the_zone_is_built_with_no_year_of_its_holes() -> None:
    _read, ends = _table()
    block = {"name": "eff_end", "role": "datetime", "missing_by_source": {HOLE: sum(1 for cell in ends if cell == HOLE)}}
    assert cli._holes_published(block) == (HOLE,)
    assert cli._holes_published({"role": "datetime", "missing_by_source": {}}) == () and cli._holes_published(None) == ()
    # A column of another role (a number beside its sentinel) is never read otherwise by the dates zone.
    assert cli._holes_published({"role": "continuous", "missing_by_source": {"9999999": 40}}) == ()
    starts = _read["eff_start"]
    built = inside_dates.build_zone({"eff_start": starts, "eff_end": inside_dates.holes_blanked(ends, (HOLE,))})
    assert 9999 not in built["columns"]["eff_end"]["calendar"]["years"]  # type: ignore[index]
    raw = inside_dates.build_zone({"eff_start": starts, "eff_end": ends})
    assert 9999 in raw["columns"]["eff_end"]["calendar"]["years"]  # type: ignore[index]
    assert inside_dates.holes_blanked(starts, (HOLE,)) is starts


def test_the_ties_never_deal_a_hole_s_gap() -> None:
    draw = random.Random(12)
    starts: "list[str]" = []
    ends: "list[str]" = []
    for _row in range(ROWS):
        start = datetime.date(2023, 1, 1) + datetime.timedelta(days=draw.randint(0, 700))
        starts += [start.isoformat()]
        ends += [HOLE if draw.random() < 0.1 else (start + datetime.timedelta(days=draw.randint(1, 30))).isoformat()]
    zone = inside_dates.build_zone({"eff_start": starts, "eff_end": inside_dates.holes_blanked(ends, (HOLE,))})
    chain = zone["columns"]["eff_end"]["chain"]  # type: ignore[index]
    assert isinstance(chain, dict)
    # A tie of no term: each gap dealt within its weekday by noise alone (lane STATS-B's form).
    chain["tie"] = {"terms": [], "coefficients": [0.0], "residual": 1.0, "dependents": []}
    cells = {"eff_start": starts, "eff_end": ends}
    holes = [row for row in range(ROWS) if ends[row] == HOLE]
    moved = inside_dates.tied_again(zone, cells, ROWS, 5, (), holes={"eff_end": (HOLE,)})
    assert "eff_end" in moved
    assert all(moved["eff_end"][row] == HOLE for row in holes)
    assert sum(1 for cell in moved["eff_end"] if cell.startswith("9999")) == len(holes)
    unread = inside_dates.tied_again(zone, cells, ROWS, 5)
    assert sum(1 for row in holes if unread["eff_end"][row] == HOLE) < len(holes)
