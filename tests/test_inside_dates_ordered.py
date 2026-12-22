"""Gate file of lane STATS-F: a date column that always follows its reference chains to it whatever its gap's spread.

WHAT WAS BROKEN (lane CAT-B's finding). The dates zone chains a column to its nearest earlier date column only where
the gap between them spreads at most half the column's own spread; any other column is drawn alone, from its own
calendar, and the writer then pushes a date that falls before an earlier one it always follows up to it. An end
1 to 900 days after its start on every real row (the health data zoo's time-edge table, its starts over two years)
spreads its gap more than half its own spread, so it was drawn alone: 1,656 of 12,078 twin ends equalled their start
and 1,653 lay more than 900 days after it, where no real one does, and every duration read from the pair was wrong on
about a quarter of the rows (releases 36 and 37 alike). Such a column now chains (`inside_dates.ORDERED_CHAINS`).

WHAT IS HELD (each clause red on its mutant, lane STATS-F's report):

* An end that follows its start on every row is chained to it, and the dates zone alone writes its gaps as the real
  ones: none of nought days, none past the real longest, every tenth within a few days of the real one (mutant: the
  ordered chain off).
* A column with no order to its reference stands alone as before, its own calendar its own (mutant: the order not
  read).
* An end written as a far-off stand-in on many rows (an open end of 9999-12-31, read as a date) stands alone too, and
  every one of its rows keeps the stand-in: no end is written into another year past or before it (mutant: the
  spill not read).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import datetime
import random

from synthtwin import inside_dates

FIRST = datetime.date(2023, 1, 1)


def _pair(rows: int, seed: int, open_end: str = "") -> "dict[str, list[str]]":
    """A start over two years and, on six rows in ten, an end 1 to 900 days after it; on the others `open_end`."""
    draw = random.Random(seed)
    starts: "list[str]" = []
    ends: "list[str]" = []
    for _row in range(rows):
        start = FIRST + datetime.timedelta(days=draw.randint(0, 729))
        starts += [start.isoformat()]
        ends += [open_end if draw.random() < 0.4 else (start + datetime.timedelta(days=draw.randint(1, 900))).isoformat()]
    return {"eff_start": starts, "eff_end": ends}


def _gaps(columns: "dict[str, list[str]]") -> "list[int]":
    out: "list[int]" = []
    for start, end in zip(columns["eff_start"], columns["eff_end"]):
        if start and end and not end.startswith("9999"):
            out += [(datetime.date.fromisoformat(end) - datetime.date.fromisoformat(start)).days]
    return sorted(out)


def _tenths(gaps: "list[int]") -> "list[int]":
    return [gaps[(k * len(gaps)) // 10] for k in range(1, 10)]


def test_an_end_that_follows_its_start_is_chained_and_keeps_its_gaps() -> None:
    columns = _pair(20_000, 3)
    zone = inside_dates.build_zone(columns)
    chain = zone["columns"]["eff_end"]["chain"]  # type: ignore[index]
    assert isinstance(chain, dict) and chain["reference"] == "eff_start" and chain["ordered"] is True
    real = _gaps(columns)
    for seed in (0, 1):
        written = inside_dates.write_dates(zone, 20_000, seed=seed)
        twin = _gaps(written)
        assert twin and twin[0] >= 1 and twin[-1] <= real[-1], (twin[0], twin[-1], real[-1])
        assert max(abs(a - b) for a, b in zip(_tenths(twin), _tenths(real))) <= 12, (_tenths(twin), _tenths(real))


def test_a_column_with_no_order_to_its_reference_stands_alone() -> None:
    """A second date up to 400 days either side of the first, its gap wider than half its own spread: no order ties
    it, so it stands alone as before, though another row's first date moved by its gap would stay in its range."""
    draw = random.Random(5)
    first = [FIRST + datetime.timedelta(days=draw.randint(0, 729)) for _row in range(20_000)]
    columns = {
        "first": [day.isoformat() for day in first],
        "second": [(day + datetime.timedelta(days=draw.randint(-400, 400))).isoformat() for day in first],
    }
    zone = inside_dates.build_zone(columns)
    assert zone["columns"]["second"]["chain"] is None  # type: ignore[index]


def test_an_open_end_written_as_a_far_stand_in_stands_alone_and_keeps_it() -> None:
    columns = _pair(20_000, 7, open_end="9999-12-31")
    zone = inside_dates.build_zone(columns)
    # the premise: it follows its start on every row, its gaps far wider than half its own spread
    assert inside_dates.ORDERED_CHAINS
    assert zone["columns"]["eff_end"]["chain"] is None  # type: ignore[index]
    held = sum(1 for cell in columns["eff_end"] if cell == "9999-12-31")
    written = inside_dates.write_dates(zone, 20_000, seed=0)["eff_end"]
    # ...its far month as many rows as the real table's, and no end in another far year (drawn alone, the zone deals
    # that month's rows over its days; a hole read blank, lane CAT-B's, keeps the stand-in's own spelling)
    assert sum(1 for cell in written if cell.startswith("9999-12")) == held
    assert not [cell for cell in written if cell.startswith("99") and not cell.startswith("9999-12")]
