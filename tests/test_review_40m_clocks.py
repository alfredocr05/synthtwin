"""The outside review of release 40m, items 6, 7 and 9: lane FIXI1's clock links and stays' trade beside the stored
durations and lane FIXH1's stays.

* ITEM 6. The clock links run after the stored durations (`cli._clocks_linked` after `_durations_placed`) and moved the
  time of a date a stored duration of minutes measures: a stay counted in minutes from its admission, placed on 5,512
  of 6,000 rows, kept on 8 once the links had run. A link now never changes the gap between the two dates of a stored
  duration of hours, minutes, seconds or days of 24 hours (a count of calendar days fixes the days alone, which no
  link moves): such a row keeps its times (`inside_dates._held_gaps`, `_group_linked`), and a row the orders' last
  hold changed so takes back the dates it came in with.
* ITEM 7. A link drew each row apart, so a date several rows share -- a stay's admission and discharge written on each
  of its ten rows -- took several times: 1,000 patients of two stays of ten rows, every one of the 2,000 stays left with
  several discharge times. The rows holding one date of a column for one person now take one link, drawn on the first
  of them (`inside_dates._link_groups`; the person column handed with the dates, `cli._clocks_linked`).
* ITEM 9. A blocked row of the stays' trade read every gap of its donor index and sorted them before its first try,
  and passed over every traded donor again: the gaps read grew six times when the rows doubled. The index now holds its
  gaps in order (`inside_dates._Donors`), read outward from the gap wanted by a binary search, each gap's traded donors
  passed once for every later row, at most `TRADE_READS` gaps and donors read for one blocked row; every trade the
  index made before it makes in the same order.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed. Counts
only.
"""

from __future__ import annotations

import datetime
import random

import pytest

import test_times_of_one_day as fixi1
from synthtwin import inside_dates


def _iso(moment: datetime.datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S")


# -- item 6: a stored duration finer than a day ----------------------------------------------------------------------


def _minutes_held(cells: "dict[str, list[str]]", rows: int) -> "list[bool]":
    """Each row's stored stay in minutes equal to its discharge less its admission."""
    out: "list[bool]" = []
    for row in range(rows):
        admitted, went_home = fixi1._moment(cells["adm"][row]), fixi1._moment(cells["disch"][row])
        out += [admitted is not None and went_home is not None
                and int((went_home - admitted).total_seconds() // 60) == int(cells["stay_minutes"][row])]
    return out


def _minutes_twin(seed: int) -> "tuple[dict[str, object], list[bool], dict[str, list[str]]]":
    """Lane FIXI1's operations table with the stay stored in MINUTES from admission to discharge: its dates zone (a
    stored duration and clock links), a twin's dates with the table's own stays dealt to other rows and placed on them
    (`durations_held`), the rows the stay then holds on, and the cells."""
    rows = 6000
    columns = fixi1._surgeries(rows, 41)
    columns["stay_minutes"] = [f"{int((fixi1._moment(went_home) - fixi1._moment(admitted)).total_seconds() // 60)}"
                               for admitted, went_home in zip(columns["adm"], columns["disch"])]
    gathered = inside_dates.census("pat_key", {name: "iso-datetime" for name in fixi1.DATES}, ("pat_key",), True)
    for name in ("pat_key", *fixi1.DATES, "stay_minutes"):
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(rows)
    sources = [inside_dates.TieSource("stay_minutes", "number",
                                      inside_dates.tie_held(columns["stay_minutes"], at, "number"), [], [], 0)]
    zone["durations"] = inside_dates.durations_of(zone, gathered, at, sources)
    written = inside_dates.write_dates(zone, rows, columns["pat_key"], seed=seed)
    cells = {name: list(written[name]) if name in written else list(columns[name])
             for name in inside_dates.duration_columns(zone)}
    cells["stay_minutes"] = random.Random(seed).sample(columns["stay_minutes"], rows)
    cells.update(inside_dates.durations_held(zone, cells, rows, seed))
    for name in inside_dates.clock_link_columns(zone):
        if name not in cells:
            cells[name] = list(written[name])
    return zone, _minutes_held(cells, rows), cells


def test_a_clock_link_never_breaks_a_stored_duration_of_minutes() -> None:
    """The zone stores the stay in minutes (admission to discharge) and links both dates' clocks; the stays placed hold
    on most rows, and the links leave every one of them holding. RED on release 40m's lanes (5,504 of 5,512 broken).
    MUTANT: the gaps held not read (`_held_gaps` returning none)."""
    zone, before, cells = _minutes_twin(0)
    rules = [(rule["column"], rule["start"], rule["end"], rule["unit"]) for rule in zone["durations"]]  # type: ignore[union-attr]
    assert rules == [("stay_minutes", "adm", "disch", "minute")], rules
    links = {link[0] for link in zone["clock_links"]}  # type: ignore[union-attr]
    assert {"adm", "disch"} <= links, links
    assert sum(before) >= 5000, sum(before)
    cells.update(inside_dates.clocks_linked(zone, cells, 6000, 0))
    after = _minutes_held(cells, 6000)
    assert [row for row in range(6000) if before[row] and not after[row]] == []


def test_the_held_gaps_are_the_durations_finer_than_a_day() -> None:
    """A count of calendar days fixes the days alone, which no link moves: it holds no gap; hours, minutes, seconds and
    days of 24 hours do."""
    zone = {"durations": [{"start": "a", "end": "b", "unit": "calendar"}, {"start": "a", "end": "c", "unit": "hour"},
                          {"start": "b", "end": "d", "unit": "day"}, {"start": "a", "end": "c", "unit": "minute"}]}
    assert inside_dates._held_gaps(zone) == [("a", "c"), ("b", "d")]


# -- item 7: a date several rows of a person share takes one link ----------------------------------------------------


def _stays_of_ten() -> "dict[str, list[str]]":
    """1,000 patients of two stays of ten rows: each stay's admission, procedure and discharge one date written on its
    ten rows (four stays in ten going home the day of the procedure, 1 to 7 hours after it), and the stay's key."""
    draw = random.Random(7)
    out: "dict[str, list[str]]" = {name: [] for name in ("pat_key", "stay_key", "adm", "proc", "disch")}
    first = datetime.datetime(2019, 1, 1)
    for patient in range(1000):
        for stay in range(2):
            day = first + datetime.timedelta(days=draw.randint(0, 900))
            admitted = day + datetime.timedelta(hours=draw.randint(6, 11), minutes=draw.randint(0, 59))
            procedure = admitted + datetime.timedelta(minutes=draw.randint(30, 240))
            if draw.random() < 0.4:
                went_home = procedure + datetime.timedelta(minutes=draw.randint(60, 400))
            else:
                home_day = procedure.date() + datetime.timedelta(days=draw.randint(1, 6))
                went_home = datetime.datetime(home_day.year, home_day.month, home_day.day, draw.randint(9, 17),
                                              draw.randint(0, 59))
            for _row in range(10):
                out["pat_key"] += [f"P{10000 + patient}"]
                out["stay_key"] += [f"S{20000 + 2 * patient + stay}"]
                out["adm"] += [_iso(admitted)]
                out["proc"] += [_iso(procedure)]
                out["disch"] += [_iso(went_home)]
    return out


def _split_stays(cells: "dict[str, list[str]]", stays: "list[str]", name: str) -> int:
    """The stays whose rows hold more than one date of a column."""
    held: "dict[str, set[str]]" = {}
    for stay, cell in zip(stays, cells[name]):
        held.setdefault(stay, set()).add(cell)
    return sum(1 for dates in held.values() if len(dates) > 1)


def test_a_date_a_stay_writes_on_every_row_takes_one_link() -> None:
    """The discharge's link to its admission moves the discharge on many rows, and no stay is left with two discharge
    times -- the rows grouped by the date and the person column handed with the dates. RED on release 40m's lanes
    (2,000 stays of 2,000 split). MUTANT: a group a row (`_link_groups` keyed by the row)."""
    columns = _stays_of_ten()
    names = ("adm", "proc", "disch")
    zone = inside_dates.build_zone({name: columns[name] for name in ("pat_key", *names)}, "pat_key",
                                   {name: "iso-datetime" for name in names}, ("pat_key",), True)
    links = {link[0]: [partner[0] for partner in link[1]] for link in zone["clock_links"]}  # type: ignore[union-attr]
    assert "disch" in links, links
    cells = {name: list(columns[name]) for name in names}
    cells["pat_key"] = list(columns["pat_key"])
    moved = inside_dates.clocks_linked(zone, cells, 20_000, 0)
    assert "disch" in moved
    assert sum(1 for before, after in zip(columns["disch"], moved["disch"]) if before != after) >= 2000
    cells.update(moved)
    for name in names:
        assert _split_stays(cells, columns["stay_key"], name) == 0, name


def test_rows_of_different_persons_sharing_a_date_are_never_tied() -> None:
    """Without the person column the rows are drawn each alone, as release 40l's lanes drew them: the grouping ties only
    one person's rows, never two persons who hold one date by chance."""
    assert inside_dates._link_groups([5, 5, 5], [60, 60, 60], None) == [[0], [1], [2]]
    assert inside_dates._link_groups([5, 5, 5, 6], [60, 60, 60, -1], ["a", "b", "a", "a"]) == [[0, 2], [1]]


# -- item 9: the stays' trade reads a bounded part of its index ------------------------------------------------------


def _blocking_table(rows: int) -> "dict[str, list[str]]":
    """One row an operation: an admission on a whole minute, a procedure 600 to 36,000 seconds after it (chained to it
    by minutes, so its gaps are as many as its rows), a discharge on a whole minute at least half an hour after the
    procedure, and the stay in minutes from admission to discharge."""
    draw = random.Random(9)
    out: "dict[str, list[str]]" = {name: [] for name in ("pat_key", "adm", "disch", "proc", "stay_minutes")}
    first = datetime.datetime(2019, 1, 1)
    for row in range(rows):
        admitted = first + datetime.timedelta(days=draw.randint(0, 900), hours=draw.randint(6, 11),
                                              minutes=draw.randint(0, 59))
        gap = draw.randint(600, 36_000)
        went_home = admitted + datetime.timedelta(minutes=max(gap // 60 + 30, draw.randint(60, 4 * 1440)))
        out["pat_key"] += [f"P{100000 + row}"]
        out["adm"] += [_iso(admitted)]
        out["disch"] += [_iso(went_home)]
        out["proc"] += [_iso(admitted + datetime.timedelta(seconds=gap))]
        out["stay_minutes"] += [f"{int((went_home - admitted).total_seconds() // 60)}"]
    return out


class _Counted(dict):  # type: ignore[type-arg]
    """A donor index's gaps, every gap read counted."""

    reads = 0

    def __iter__(self):  # type: ignore[no-untyped-def]
        for key in dict.__iter__(self):
            _Counted.reads += 1
            yield key

    def __getitem__(self, key):  # type: ignore[no-untyped-def]
        _Counted.reads += 1
        return dict.__getitem__(self, key)


def _trade_reads(rows: int) -> "tuple[int, int]":
    """The stays placed on the table's own dates (the stays dealt to other rows): the blocked rows' trades and the gaps
    of the donor index they read."""
    columns = _blocking_table(rows)
    names = ("adm", "disch", "proc")
    gathered = inside_dates.census("pat_key", {name: "iso-datetime" for name in names}, ("pat_key",), True)
    for name in ("pat_key", *names, "stay_minutes"):
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(rows)
    sources = [inside_dates.TieSource("stay_minutes", "number",
                                      inside_dates.tie_held(columns["stay_minutes"], at, "number"), [], [], 0)]
    zone["durations"] = inside_dates.durations_of(zone, gathered, at, sources)
    chain = zone["columns"]["proc"]["chain"]  # type: ignore[index]
    assert chain["reference"] == "adm" and chain["scale"] == "minute", chain  # type: ignore[index]
    cells = {name: list(columns[name]) for name in inside_dates.duration_columns(zone)}
    cells["stay_minutes"] = random.Random(1).sample(columns["stay_minutes"], rows)
    indexed = inside_dates._donors_of
    traded = inside_dates._traded
    calls = [0]

    def counted_index(*arguments: object) -> object:
        found = indexed(*arguments)  # type: ignore[arg-type]
        if isinstance(found, dict):
            return _Counted(found)
        found.by_gap = _Counted(found.by_gap)
        return found

    def counted_trade(*arguments: object) -> bool:
        calls[0] += 1
        return traded(*arguments)  # type: ignore[arg-type]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside_dates, "_donors_of", counted_index)
        patch.setattr(inside_dates, "_traded", counted_trade)
        _Counted.reads = 0
        inside_dates.durations_held(zone, cells, rows, 0)
    return calls[0], _Counted.reads


def test_the_trade_reads_a_bounded_part_of_its_index() -> None:
    """At 4,000 and 8,000 rows the blocked rows try to trade (a hundred and more), and each reads at most a few gaps of
    the index, however many it holds. RED on release 40m's lanes: every blocked row read every gap, 29,560 gaps at
    4,000 rows and 180,960 at 8,000. MUTANT: every gap of the index read before the first try, as release 40m's lanes
    read them."""
    for rows in (4000, 8000):
        calls, reads = _trade_reads(rows)
        assert calls >= 100, (rows, calls)
        assert reads <= 16 * calls, (rows, calls, reads)
