"""A persons' timeline keeps its months on the route that writes the inside record (lane MONTHS).

THE DEFECT (release 40e, the health data zoo at 20,000 rows on the shipped
route). A date column several rows a person hold is drawn as a timeline: each
person's first date, then the gaps between the person's dates. Nothing held
the months of all its dates where the description does not publish them at
their counts, so the monthly census drifted: OMOP measurements off by 9 per
cent a month on average (a fresh sample of the same size: about 3), a season
the real table does not have (chi-square 116 against 16) and a trend; the
admissions with busy days lost November's busy month (871 against 1,880)
and the step at January 2024 an interrupted time series reads (level change
-0.021, p 0.47, against the real -0.126, p < 0.001).

THE RULE (`inside_dates`, `TIMELINE_MONTHS_HELD`). The generate step names the
timeline whose description does not publish its months at their counts
(`generation.months_published`), and its persons are moved, each person's
dates together and by whole weeks, until its months hold the column's own
calendar's shares (`_calendar_bins`): the record's calendar keeps each month's
real share of the column's dates. A month fewer persons than the floor hold
is never held alone: it is pooled with its neighbours into a block the floor
holds (`_month_blocks`), whose dates go to its month the floor holds alone.
Every gap, weekday and clock within a person, and every date chained to the
timeline, stands.

These cases check VALUES: monthly counts, a busy month's ratio, a step, each
person's gaps and weekdays. The tables are invented here, drawn from their
seeds at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import csv
import dataclasses
import datetime
import io
import json
import pathlib
import random
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
from synthtwin import contract, generation, grains, inside, inside_dates, installation, offset_rules, parsing

PERSONS = 2000
MONTHS = 24


def _weights() -> "list[float]":
    """Each month of 2023 and 2024: March and November three times as busy, a fifth fewer dates from January 2024 on."""
    out: "list[float]" = []
    for k in range(MONTHS):
        busy = 3.0 if k % 12 + 1 in (3, 11) else 1.0
        out += [busy * (0.8 if k >= 12 else 1.0)]
    return out


def _table(seed: int, persons: int = PERSONS, few_last: int = 0) -> "dict[str, list[str]]":
    """Persons of one to nine visits, each visit's month drawn by `_weights` and its day evenly in the month, a
    discharge nought to four days after each; `few_last` persons more, four visits each, all in January 2025."""
    draw = random.Random(seed)
    weights = _weights()
    total = sum(weights)

    def day() -> datetime.date:
        u = draw.random() * total
        k = 0
        while u > weights[k]:
            u -= weights[k]
            k += 1
        first = datetime.date(2023 + k // 12, k % 12 + 1, 1)
        after = datetime.date(first.year + (1 if first.month == 12 else 0), first.month % 12 + 1, 1)
        return first + datetime.timedelta(days=draw.randrange((after - first).days))

    out: "dict[str, list[str]]" = {"pid": [], "visit": [], "discharge": []}
    for person in range(persons):
        many = 1 + min(8, int(draw.expovariate(1 / 2.5)))
        for seen in sorted(day() for _visit in range(many)):
            out["pid"] += [f"P{person:05d}"]
            out["visit"] += [seen.isoformat()]
            out["discharge"] += [(seen + datetime.timedelta(days=draw.randint(0, 4))).isoformat()]
    for extra in range(few_last):
        for k in range(4):
            seen = datetime.date(2025, 1, 2 + 7 * k)
            out["pid"] += [f"Q{extra:03d}"]
            out["visit"] += [seen.isoformat()]
            out["discharge"] += [seen.isoformat()]
    return out


def _zone(table: "dict[str, list[str]]", floor: int = 11) -> "dict[str, object]":
    zone = inside_dates.build_zone(table, "pid", {"visit": "iso-date", "discharge": "iso-date"}, ("pid",), True,
                                   floor=floor)
    # The record is written and read back as JSON, as the inside record is.
    return json.loads(json.dumps(zone))


def _written(zone: "dict[str, object]", table: "dict[str, list[str]]", held: bool) -> "dict[str, list[str]]":
    return inside_dates.write_dates(zone, len(table["pid"]), people=table["pid"], seed=1, months_held=frozenset(),
                                    months_calendar=frozenset({"visit"}) if held else None)


def _months(cells: "list[str]") -> "collections.Counter[str]":
    return collections.Counter(cell[:7] for cell in cells if cell)


def _mean_off(real: "collections.Counter[str]", twin: "collections.Counter[str]") -> float:
    return sum(abs(twin[month] - real[month]) / real[month] for month in real) / len(real)


def _key(text: str) -> int:
    return int(text[:4]) * 12 + int(text[5:7]) - 1


def test_a_timelines_months_are_its_calendars() -> None:
    table = _table(3)
    zone = _zone(table)
    real = _months(table["visit"])
    drawn = _months(_written(zone, table, False)["visit"])
    held = _months(_written(zone, table, True)["visit"])
    # the premise: drawn as first dates and gaps, the months drift and the busy months flatten
    assert _mean_off(real, drawn) > 0.10, _mean_off(real, drawn)
    assert drawn["2023-03"] / drawn["2023-02"] < 0.8 * real["2023-03"] / real["2023-02"]
    # held: every month the real month's count, the busy month's ratio and the step with them
    for month in real:
        assert abs(held[month] - real[month]) <= max(2, 0.01 * real[month]), (month, real[month], held[month])
    assert sum(held.values()) == sum(real.values())
    for busy, quiet in (("2023-03", "2023-02"), ("2023-11", "2023-10"), ("2024-03", "2024-02"), ("2024-11", "2024-10")):
        assert abs(held[busy] / held[quiet] - real[busy] / real[quiet]) <= 0.05 * real[busy] / real[quiet]

    def year(counted: "collections.Counter[str]", which: str) -> int:
        return sum(count for month, count in counted.items() if month.startswith(which))

    assert abs(year(held, "2024") / year(held, "2023") - year(real, "2024") / year(real, "2023")) <= 0.01
    # ...and the same zone and seed write the same cells
    assert _written(zone, table, True) == _written(zone, table, True)


def test_each_persons_gaps_weekdays_and_stays_stand() -> None:
    table = _table(5)
    zone = _zone(table)
    assert isinstance(zone["timeline"], dict) and zone["columns"]["discharge"]["chain"] is not None
    drawn = _written(zone, table, False)
    held = _written(zone, table, True)
    moved = 0
    for row in range(len(table["pid"])):
        before = datetime.date.fromisoformat(drawn["visit"][row])
        after = datetime.date.fromisoformat(held["visit"][row])
        assert (after - before).days % 7 == 0, row
        assert before.weekday() == after.weekday()
        stay_before = datetime.date.fromisoformat(drawn["discharge"][row]) - before
        stay_after = datetime.date.fromisoformat(held["discharge"][row]) - after
        assert stay_before == stay_after, row
        moved += 1 if after != before else 0
    assert moved > len(table["pid"]) // 10
    assert _gaps(table["pid"], drawn["visit"]) == _gaps(table["pid"], held["visit"])


def _gaps(people: "list[str]", cells: "list[str]") -> "dict[str, list[int]]":
    """Each person's gaps in days between consecutive dates, in order."""
    by: "dict[str, list[datetime.date]]" = {}
    for person, cell in zip(people, cells):
        by.setdefault(person, []).append(datetime.date.fromisoformat(cell))
    out: "dict[str, list[int]]" = {}
    for person, days in by.items():
        ordered = sorted(days)
        out[person] = [(later - earlier).days for earlier, later in zip(ordered, ordered[1:])]
    return out


def test_a_month_few_persons_hold_is_never_held_alone() -> None:
    table = _table(7, few_last=5)
    zone = _zone(table)
    december, january = _key("2024-12"), _key("2025-01")
    assert zone["timeline"]["month_blocks"] == [[december, january, december]]
    real = _months(table["visit"])
    assert real["2025-01"] == 20
    written = _written(zone, table, True)["visit"]
    held = _months(written)
    # the five persons' month is not written at its count: its dates went to December, held by the floor
    assert held["2025-01"] == 0
    # ...and narrowing the room moved no date by days: every date keeps the weekday it was drawn on
    drawn = _written(zone, table, False)["visit"]
    assert [datetime.date.fromisoformat(cell).weekday() for cell in drawn] == [
        datetime.date.fromisoformat(cell).weekday() for cell in written]
    assert abs(held["2024-12"] - (real["2024-12"] + real["2025-01"])) <= 2
    # ...and with the floor at five, that month is held alone, at its count
    lowered = _zone(table, floor=5)
    assert lowered["timeline"]["month_blocks"] == []
    assert abs(_months(_written(lowered, table, True)["visit"])["2025-01"] - 20) <= 1


def test_a_month_only_unnamed_rows_hold_is_never_held_alone() -> None:
    """Rows whose person cell is empty belong to no timeline, but the floor weighs their month: seven such rows alone
    in January 2025 are not written at their count."""
    table = _table(11)
    for k in range(7):
        table["pid"] += [""]
        table["visit"] += [f"2025-01-{3 + k:02d}"]
        table["discharge"] += [f"2025-01-{3 + k:02d}"]
    zone = _zone(table)
    assert zone["timeline"]["month_blocks"] == [[_key("2024-12"), _key("2025-01"), _key("2024-12")]]
    assert _months(_written(zone, table, True)["visit"])["2025-01"] == 0
    # ...and twelve such rows are still ONE unknown person, as the key rule reads every row naming nobody (release
    # 40f's outside review, item 3: the census counts holders as the description's floor and the table's floor of
    # people do, `taxonomy.people_in`): their month is pooled whatever their number of rows
    for k in range(5):
        table["pid"] += [""]
        table["visit"] += [f"2025-01-{12 + k:02d}"]
        table["discharge"] += [f"2025-01-{12 + k:02d}"]
    assert _zone(table)["timeline"]["month_blocks"] == [[_key("2024-12"), _key("2025-01"), _key("2024-12")]]
    # ...while twelve rows of twelve NAMED persons hold their month as a month of twelve holders does
    named = _table(11)
    for k in range(12):
        named["pid"] += [f"N{k:02d}"]
        named["visit"] += [f"2025-01-{3 + k:02d}"]
        named["discharge"] += [f"2025-01-{3 + k:02d}"]
    assert _zone(named)["timeline"]["month_blocks"] == []


def _stamped(seed: int, persons: int) -> "dict[str, list[str]]":
    """Two visits a person over 2024, every one at 09:00 local time, written with the offset of a United States
    eastern clock (summer time from 10 March to 3 November)."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"pid": [], "seen": []}
    for person in range(persons):
        for _visit in range(2):
            day = datetime.date(2024, 1, 1) + datetime.timedelta(days=draw.randrange(366))
            summer = datetime.date(2024, 3, 10) <= day < datetime.date(2024, 11, 3)
            out["pid"] += [f"P{person:05d}"]
            out["seen"] += [f"{day.isoformat()}T09:00:00{'-04:00' if summer else '-05:00'}"]
    return out


def test_a_date_moved_across_a_change_of_clocks_keeps_its_local_clock() -> None:
    table = _stamped(19, 3000)
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {"seen": "iso-datetime"}, ("pid",), True)))
    rows = len(table["pid"])
    written = {}
    for held in (False, True):
        written[held] = inside_dates.write_dates(zone, rows, people=table["pid"], seed=3, months={"seen": table["seen"]},
                                                 months_held=frozenset(),
                                                 months_calendar=frozenset({"seen"}) if held else None)["seen"]
    real = _months(table["seen"])
    assert _mean_off(real, _months(written[False])) > 0.03
    assert _mean_off(real, _months(written[True])) <= 0.01
    moved = 0
    for before, after in zip(written[False], written[True]):
        # the local clock and the local weekday each date was drawn with, whatever change of clocks it crossed
        assert before[11:19] == after[11:19], (before, after)
        assert datetime.date.fromisoformat(before[:10]).weekday() == datetime.date.fromisoformat(after[:10]).weekday()
        moved += 1 if (before[19:] != after[19:]) else 0
    assert moved > 0


def test_a_tight_room_moves_no_date_by_days() -> None:
    """A thousand persons, each two days ten times over, 55 days apart inside January and February 2024, five of them
    ending in March: March, under the floor, is counted with February, and the room narrowed to January and February
    leaves most persons no whole-week move. Those keep the column's months: no date moves by days, no weekday is
    given up, and March is not written at its count (the lane's outside review, item 3)."""
    out: "dict[str, list[str]]" = {"pid": [], "seen": []}
    for person in range(1000):
        first = datetime.date(2024, 1, 1) + datetime.timedelta(days=person % 28)
        second = (min(first + datetime.timedelta(days=55), datetime.date(2024, 2, 29)) if person < 995
                  else datetime.date(2024, 3, 31))
        for day in (first, second):
            for _copy in range(10):
                out["pid"] += [f"P{person:04d}"]
                out["seen"] += [day.isoformat()]
    zone = json.loads(json.dumps(inside_dates.build_zone(out, "pid", {"seen": "iso-date"}, ("pid",), True)))
    assert zone["timeline"]["month_blocks"] == [[_key("2024-02"), _key("2024-03"), _key("2024-02")]]
    written = {}
    for held in (False, True):
        written[held] = inside_dates.write_dates(zone, len(out["pid"]), people=out["pid"], seed=1,
                                                 months_held=frozenset(),
                                                 months_calendar=frozenset({"seen"}) if held else None)["seen"]
    for before, after in zip(written[False], written[True]):
        assert (datetime.date.fromisoformat(after) - datetime.date.fromisoformat(before)).days % 7 == 0, (before, after)
    assert _months(written[True])["2024-03"] != _months(out["seen"])["2024-03"]


def test_a_damaged_block_is_refused_in_words() -> None:
    calendar = {"years": [2023], "cells": [[10] * 84]}
    for block in ([_key("2023-01"), _key("2023-01") + 10_000, -1], [_key("2022-11"), _key("2023-02"), -1],
                  [_key("2023-03"), _key("2023-05"), _key("2023-07")], [_key("2023-01"), 10 ** 12, -1]):
        with pytest.raises(inside_dates.DatesError, match="damaged"):
            inside_dates._calendar_bins(calendar, 1000, [block])
    with pytest.raises(inside_dates.DatesError, match="damaged"):
        inside_dates._calendar_bins(calendar, 1000, [[_key("2023-05"), _key("2023-06"), -1],
                                                     [_key("2023-02"), _key("2023-03"), -1]])


def test_a_raised_floor_reads_each_date_once() -> None:
    """The floor's census of a month keeps its few holders in place (the lane's outside review, item 7): at a floor of
    60,000, 120,000 persons over two months are read in a fraction of a second; a census that copied a month's
    holders at each new one copied some 3.6 billion of them."""
    import time

    many = {f"P{k:06d}": [(0, 0, 19358 + (k % 2) * 40)] for k in range(120_000)}
    started = time.perf_counter()
    blocks = inside_dates._month_blocks(many, 60_000, {})
    assert time.perf_counter() - started < 3.0
    assert blocks == []


def _person_days(spec: "dict[str, list[str]]") -> "dict[str, list[tuple[int, int, int]]]":
    out: "dict[str, list[tuple[int, int, int]]]" = {}
    for person, cells in spec.items():
        out[person] = [(0, 0, (datetime.date.fromisoformat(cell) - datetime.date(1970, 1, 1)).days) for cell in cells]
    return out


def test_the_blocks_are_counted_in_persons_and_hold_no_count() -> None:
    cache: "dict[int, tuple[int, int, int]]" = {}
    big = {f"B{k:02d}": ["2023-03-05", "2023-04-05", "2023-05-05"] for k in range(11)}
    # a month of thirty rows held by five persons is under the floor of persons, whatever its rows
    many_rows = {f"F{k}": [f"2023-02-{day:02d}" for day in range(1, 7)] for k in range(5)}
    blocks = inside_dates._month_blocks(_person_days({**big, **many_rows}), 11, cache)
    assert blocks == [[_key("2023-02"), _key("2023-03"), _key("2023-03")]]
    # a run of months each of three persons closes once its DISTINCT persons reach the floor, held by none alone
    # (months of three persons each, June to October: June to September reach twelve persons; October, left at the
    # end under the floor, joins that block)
    run = {f"R{k:02d}": [f"2023-{6 + k // 3:02d}-10"] for k in range(15)}
    blocks = inside_dates._month_blocks(_person_days({**big, **run}), 11, cache)
    assert blocks == [[_key("2023-06"), _key("2023-10"), -1]], blocks
    # ...a month under the floor after one the floor holds alone joins that month
    late = {f"L{k}": ["2023-06-10"] for k in range(4)}
    assert inside_dates._month_blocks(_person_days({**big, **late}), 11, cache) == [
        [_key("2023-05"), _key("2023-06"), _key("2023-05")]]
    # every month the floor holds alone: no block
    assert inside_dates._month_blocks(_person_days(big), 11, cache) == []
    # a block held by none alone spreads its dates by the days of its months, never by the months' own counts (June's
    # share is ten times each other month's)
    calendar = {"years": [2023], "cells": [[0] * 35 + [100] * 7 + [10] * 28 + [0] * 14]}
    bins = inside_dates._calendar_bins(calendar, 1000, [[_key("2023-06"), _key("2023-10"), -1]])
    counted = collections.Counter(bin_ // 2 for bin_ in bins)
    assert sum(counted.values()) == 1000
    lengths = {6: 30, 7: 31, 8: 31, 9: 30, 10: 31}
    for month, length in lengths.items():
        assert abs(counted[_key(f"2023-{month:02d}")] - 1000 * length / 153) < 1, (month, counted)
    # ...and, a block held by one month alone, every date of the block goes to that month
    bins = inside_dates._calendar_bins(calendar, 1000, [[_key("2023-06"), _key("2023-07"), _key("2023-06")]])
    counted = collections.Counter(bin_ // 2 for bin_ in bins)
    assert counted[_key("2023-07")] == 0
    assert counted[_key("2023-06")] == 1000 - sum(counted[_key(f"2023-{month:02d}")] for month in (8, 9, 10))


def test_an_old_record_and_the_switch_off_draw_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    table = _table(9)
    zone = _zone(table)
    old = json.loads(json.dumps(zone))
    del old["timeline"]["month_blocks"]
    # a record written before the blocks: the timeline drawn as it was, the column named or not
    assert _written(old, table, True) == _written(old, table, False) == _written(zone, table, False)
    monkeypatch.setattr(inside_dates, "TIMELINE_MONTHS_HELD", False)
    off = _zone(table)
    assert "month_blocks" not in off["timeline"]
    assert off == old


def _column_block(described: "contract.Profile", name: str) -> "contract.ColumnBlock":
    return next(column for column in described.columns if column.name == name)


def _admissions_table(rows: int, seed: int) -> str:
    """Several rows a person: a person's number, the visit (busy months and a step, as `_table`) and an age."""
    table = _table(seed, persons=rows // 3)
    draw = random.Random(f"months-held-{seed}")
    lines = ["pid,visit,age"]
    for person, visit in zip(table["pid"][:rows], table["visit"][:rows]):
        lines += [f"{person},{visit},{int(min(89.0, max(18.0, draw.gauss(55.0, 15.0))))}"]
    return "\n".join(lines) + "\n"


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> "tuple[str, contract.Profile, str, str]":
    """The table through the shipped commands, the battery's truthful answers (route S), its person named: the real
    text, the description, the twin and the twin's report. Its private folder is the test's own (a temporary folder
    holds no record)."""
    folder = tmp_path_factory.mktemp("timeline-months") / "product"
    real = _admissions_table(24000, 11)
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        patch.setitem(T.FILES, "TL", "visits.csv")
        patch.setitem(T.KNOWS, "TL", {"pid": "identifier", "age": "measurement"})
        patch.setitem(T.AGES, "TL", ("age",))
        patch.setitem(T.PERSON, "TL", "pid")
        product = B.make_twins(folder, "TL", real, (0,), False)
    assert product.twins, product.errors
    assert sorted(places.private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
    described = contract.load_profile(f"{folder / 'out' / 'visits-profile.json'}")
    reports = sorted((folder / "out").glob("*twin-report.txt"))
    assert reports, sorted(path.name for path in (folder / "out").iterdir())
    return real, described, product.twins[0], reports[0].read_text(encoding="utf-8")


def _column(text: str, name: str) -> "list[str]":
    rows = list(csv.reader(io.StringIO(text)))
    at = rows[0].index(name)
    return [row[at] for row in rows[1:] if row]


def test_the_shipped_commands_hold_the_timelines_months(made) -> None:  # type: ignore[no-untyped-def]
    real, described, twin, report = made
    visit = _column_block(described, "visit")
    # the premise: the description does not publish the visits' months at their counts
    assert not generation.months_published(visit)
    real_months, twin_months = _months(_column(real, "visit")), _months(_column(twin, "visit"))
    # every month at its count, within a hundredth (the trajectories zone writes the dates a second time over the
    # patients its rows form: held to the first writing's months instead, a month stood 24 rows off of 802)
    for month in real_months:
        assert abs(twin_months[month] - real_months[month]) <= max(3, 0.01 * real_months[month]), (
            month, real_months[month], twin_months[month])
    assert abs(twin_months["2023-11"] / twin_months["2023-10"] - real_months["2023-11"] / real_months["2023-10"]) <= 0.1
    # ...and the twin's report says so of that column, not that it keeps the description's own twin's months
    flat = " ".join(report.split())
    assert " ".join(generation.INSIDE_TIMELINE_MONTHS_NOTE.split()) in flat
    assert " ".join(generation.INSIDE_DATES_NOTE.split()) not in flat


def test_months_are_published_only_where_every_month_is_listed_at_its_count(made) -> None:  # type: ignore[no-untyped-def]
    _real, described, _twin, _report = made
    visit = _column_block(described, "visit")
    assert isinstance(visit.facts, contract.DatetimeFacts)
    at_month = grains.Grain(grains.MONTH, grains.Reading(grains.DATE, "iso-date"), visit.n_present, ())
    starts = [(datetime.date(2023 + k // 12, k % 12 + 1, 1) - datetime.date(1970, 1, 1)).days for k in range(MONTHS)]
    heavy = tuple((day, 1000) for day in starts[1:MONTHS - 1])
    ends = (contract.TailFacts("2023-02-01", 1000, None, None, ("2023-01-01",)),
            contract.TailFacts("2024-12-01", 1000, None, None, ("2024-12-01",)))
    listed = dataclasses.replace(visit, time_grain=at_month, n_present=MONTHS * 1000, n_distinct=MONTHS,
                                 facts=dataclasses.replace(visit.facts, heavy_dates=heavy, low_tail=ends[0],
                                                           high_tail=ends[1], n_unparsed=0))
    assert generation.months_published(listed)
    # ...twenty cells of unread text beside them leave the months published (the dates are what is counted)
    assert generation.months_published(dataclasses.replace(
        listed, n_present=MONTHS * 1000 + 20, n_distinct=MONTHS + 1,
        facts=dataclasses.replace(listed.facts, n_unparsed=20)))
    # ...at the month with only the ladder of its percentiles, a month's count left out, or a tail naming two values
    # whose split it does not publish: not published
    assert not generation.months_published(dataclasses.replace(listed, facts=dataclasses.replace(
        listed.facts, heavy_dates=())))
    assert not generation.months_published(dataclasses.replace(listed, facts=dataclasses.replace(
        listed.facts, heavy_dates=heavy[1:])))
    assert not generation.months_published(dataclasses.replace(listed, facts=dataclasses.replace(
        listed.facts, high_tail=contract.TailFacts("2024-11-01", 2000, None, None, ("2024-11-01", "2024-12-01")),
        heavy_dates=heavy[:-1])))
    # ...and by the day, never
    assert not generation.months_published(dataclasses.replace(listed, time_grain=None))


# -- release 40f's outside review: items 3, 4 and 5 -------------------------------------------------------------------


def _patients_then(december: "list[str]") -> "dict[str, list[str]]":
    """Release 40f's outside review, item 3: 1,000 patients of 20 visits each from January to November 2024 (a
    patient's visits on consecutive days, the patients one after another through those months), then one patient more
    whose December visits, one a day, are keyed by `december`, one spelling a row."""
    start = datetime.date(2024, 1, 1)
    span = (datetime.date(2024, 11, 30) - start).days + 1
    out: "dict[str, list[str]]" = {"pid": [], "visit": []}
    for patient in range(1000):
        for visit in range(20):
            out["pid"] += [f"P{patient + 1:04d}"]
            out["visit"] += [(start + datetime.timedelta(days=(patient * 20 + visit) % span)).isoformat()]
    for visit, spelling in enumerate(december):
        out["pid"] += [spelling]
        out["visit"] += [datetime.date(2024, 12, 1 + visit).isoformat()]
    return out


def _census(table: "dict[str, list[str]]") -> "list[list[int]]":
    """The floor's census of a table's months as `_timeline` hands it over: each person key trimmed, a row whose key is
    empty a row naming nobody, handed over with its place."""
    by_person: "dict[str, list[tuple[int, int, int]]]" = {}
    unnamed: "list[tuple[int, int]]" = []
    for row, (key, cell) in enumerate(zip(table["pid"], table["visit"])):
        day = (datetime.date.fromisoformat(cell) - datetime.date(1970, 1, 1)).days
        if key.strip():
            by_person.setdefault(key.strip(), []).append((0, row, day))
        else:
            unnamed += [(row, day)]
    return inside_dates._month_blocks(by_person, 11, {}, unnamed)


def _spellings_of_one_key() -> "dict[str, list[str]]":
    """A generated sweep (release 40f's outside review, item 3): a family of eleven spellings or more of one patient's
    key, every one of them the key rule's one person (`parsing.subject_key`), for each way a key is spelled apart --
    its letters' case, zeros padding its number, spaces inside it, marks between and around its letters and its
    number -- and all of them mixed."""
    letters = "qxyz"
    case = ["".join(letter.upper() if mask >> at & 1 else letter for at, letter in enumerate(letters)) + "7"
            for mask in range(1 << len(letters))]
    padded = ["QXYZ" + "0" * zeros + "7" for zeros in range(20)]
    spaced = ["QXYZ" + " " * spaces + "7" for spaces in range(1, 21)]
    marked = [f"QXYZ{mark}7" for mark in ("-", "_", ".", "/", "#", ":", "--", "=", "+", "*", "~", "|", ",")] + [
        "#QXYZ7", "QXYZ7.", "(QXYZ7)", "[QXYZ-7]", "Q-X-Y-Z-7", "'QXYZ7'", "QXYZ_-_7"]
    draw = random.Random("release 40f, item 3")
    mixed: "set[str]" = set()
    while len(mixed) < 20:
        word = "".join(letter.upper() if draw.random() < 0.5 else letter for letter in letters)
        mixed.add(draw.choice(["", "#", "("]) + word + draw.choice(["", "-", "_", " ", ".", "  "])
                  + "0" * draw.randrange(6) + "7")
    return {"case": case, "zero padding": padded, "spaces": spaced, "marks": marked, "mixed": sorted(mixed)}


def test_a_patients_spellings_are_one_holder_of_a_month() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 3. One patient's twenty December visits keyed `Q1`, `Q01`, `Q001`, ... -- one
    patient by the key rule, as the description's floor and the table's floor of people read them -- were twenty
    holders in the floor's census of the months: December was held alone, and the held twin wrote that one patient's
    count of December dates. The census reads its holders by the key rule (`inside_dates._census_holder`): December,
    under the floor, is pooled with November, dealt no date of its own, and the held twin writes none there."""
    november, december = _key("2024-11"), _key("2024-12")
    table = _patients_then(["Q" + "0" * zeros + "1" for zeros in range(20)])
    assert len(set(table["pid"])) == 1020 and len({parsing.subject_key(key) for key in table["pid"]}) == 1001
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True)))
    assert zone["timeline"]["month_blocks"] == [[november, december, november]]
    dealt = collections.Counter(bin_ // 2 for bin_ in inside_dates._calendar_bins(
        zone["columns"]["visit"]["calendar"], len(table["pid"]), zone["timeline"]["month_blocks"]))
    assert dealt[december] == 0 and dealt[november] > 0
    people = [f"S{patient:04d}" for patient in range(1001) for _visit in range(20)]
    held = inside_dates.write_dates(zone, len(people), people=people, seed=1, months_held=frozenset(),
                                    months_calendar=frozenset({"visit"}))["visit"]
    assert _months(held)["2024-12"] == 0
    # ...the generated sweep: every family of spellings of one key is one holder, its December pooled
    for family, spellings in _spellings_of_one_key().items():
        assert len({spelling.strip() for spelling in spellings}) >= 11, family
        assert {parsing.subject_key(spelling) for spelling in spellings} == {"qxyz7"}, family
        assert _census(_patients_then(spellings)) == [[november, december, november]], family
    # ...while eleven patients of eleven keys hold December alone
    assert _census(_patients_then([f"Q{patient}" for patient in range(11)])) == []


def test_rows_naming_nobody_are_one_unknown_person_of_a_month() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 3: the census reads a person as the key rule reads it, so every row naming
    nobody -- an empty cell or a spelling of nobody (`NA`, `null`, `NaT`, `#N/A`, `none`, `-`) -- is ONE unknown person,
    as the table's floor of people counts it (`taxonomy.people_in`). Nine patients and such rows in December are ten
    holders, under the floor: pooled. Counted one a spelling and one an empty row, they were seventeen, and December
    was held alone."""
    november, december = _key("2024-11"), _key("2024-12")
    nobody = ["", "", "NA", "null", "NaT", "#N/A", "none", "-"]
    table = _patients_then([f"Q{patient}" for patient in range(9)] + nobody)
    assert _census(table) == [[november, december, november]]
    zone = inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True)
    assert zone["timeline"]["month_blocks"] == [[november, december, november]]
    # ...and with one patient more, eleven holders: December held alone
    assert _census(_patients_then([f"Q{patient}" for patient in range(10)] + nobody)) == []


_EASTERN = offset_rules.parsed_rule("us -05:00")
_TICKS = inside_dates.TICKS


def _eastern(local: datetime.datetime, repeated: bool = False) -> "tuple[int, int]":
    """A United States eastern wall clock of 2024 as the zone holds a moment: its day and its ticks in universal time
    (the hour the clocks repeat read the first time, or the second where `repeated`; the hour they skip refused)."""
    assert _EASTERN is not None
    wall = int((local - datetime.datetime(1970, 1, 1)).total_seconds())
    offsets = offset_rules.in_force(_EASTERN, wall)
    assert offsets, local
    at = wall - offsets[len(offsets) - 1 if repeated else 0]
    return at // 86400, (at % 86400) * _TICKS


def _wall(day: int, tick: int) -> datetime.datetime:
    """A moment's United States eastern wall clock: the instant and the offset the rule puts in force there."""
    assert _EASTERN is not None
    at = day * 86400 + tick // _TICKS
    return datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=at + offset_rules.offset_at(_EASTERN, at))


def test_a_move_across_a_change_of_clocks_keeps_every_interval() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 4. A date moved in local time keeps its local clock (lane MONTHS's item 4),
    but a ten-minute interval of 3 March 2024, 01:55 to 02:05 (United States eastern), moved a week onto 10 March,
    whose 02:00 to 02:59 the clocks skip, came out 01:55 to 01:05, and the ordering repair made it nought. The review's
    state: 1,000 persons of 20 rows on 3 and 27 March and a calendar of March and April alike, so the hold moved every
    person a week: 10,000 intervals lost. A person is moved only where every clock and every interval among its dates
    stands (`inside_dates._clock_safe`): here by two weeks, every interval ten minutes, every local clock kept, the
    months met."""
    draw = random.Random(4)
    march = [datetime.date(2024, 3, date) for date in range(1, 32) if date != 10]
    april = [datetime.date(2024, 4, date) for date in range(1, 31)]
    real: "dict[str, list[str]]" = {"pid": [], "start": [], "end": []}
    for person in range(1000):
        for visit in range(20):
            day = draw.choice(march if visit % 2 == 0 else april)
            begun = datetime.datetime(day.year, day.month, day.day, 1, 55)
            for name, local in (("start", begun), ("end", begun + datetime.timedelta(minutes=10))):
                real[name] += [local.isoformat() + ("-04:00" if day > datetime.date(2024, 3, 10) else "-05:00")]
            real["pid"] += [f"P{person:04d}"]
    zone = json.loads(json.dumps(inside_dates.build_zone(real, "pid", {"start": "iso-datetime", "end": "iso-datetime"},
                                                         ("pid",), True)))
    assert zone["columns"]["end"]["chain"]["reference"] == "start" and zone["timeline"]["column"] == "start"
    drawn = [datetime.datetime(2024, 3, 3 if visit < 10 else 27, 1, 55) for _person in range(1000)
             for visit in range(20)]
    moments: "dict[str, tuple[list[int], list[int]]]" = {"start": ([], []), "end": ([], [])}
    for local in drawn:
        for name, at in (("start", local), ("end", local + datetime.timedelta(minutes=10))):
            day_of, tick = _eastern(at)
            moments[name][0].append(day_of)
            moments[name][1].append(tick)
    groups = [list(range(person * 20, person * 20 + 20)) for person in range(1000)]
    inside_dates._held_months(zone["columns"], zone["order"], "start", moments,
                              {"start": real["start"], "end": real["end"]}, {}, groups, frozenset(), None,
                              frozenset({"start"}), [])
    inside_dates._ordered(zone, moments)
    for row, local in enumerate(drawn):
        start = _wall(moments["start"][0][row], moments["start"][1][row])
        end = _wall(moments["end"][0][row], moments["end"][1][row])
        assert (start.time(), end.time()) == (datetime.time(1, 55), datetime.time(2, 5)), (row, start, end)
        assert (start - local).days % 7 == 0
        span = ((moments["end"][0][row] - moments["start"][0][row]) * 86400 * _TICKS
                + moments["end"][1][row] - moments["start"][1][row])
        assert span == 600 * _TICKS, (row, start, end)
    months = collections.Counter(_wall(day_of, tick).strftime("%Y-%m") for day_of, tick in zip(*moments["start"]))
    assert months == {"2024-03": 10000, "2024-04": 10000}


def test_a_move_is_taken_only_where_every_clock_and_interval_stands() -> None:
    """`inside_dates._clock_safe`, case by case (release 40f's outside review, item 4)."""
    assert _EASTERN is not None
    at = datetime.datetime

    def safe(rows: "list[list[tuple[datetime.datetime, bool]]]", move: int, names: "tuple[str, ...]" = ("start", "end"),
             ruled: "tuple[str, ...]" = ("start", "end")) -> bool:
        moments: "dict[str, tuple[list[int], list[int]]]" = {name: ([], []) for name in names}
        for row in rows:
            for name, (local, repeated) in zip(names, row):
                day_of, tick = _eastern(local, repeated)
                moments[name][0].append(day_of)
                moments[name][1].append(tick)
        clocks = {name: _EASTERN for name in ruled if _EASTERN is not None}
        return inside_dates._clock_safe(moments, list(names), clocks, list(range(len(rows))), move, {})

    def row(*locals_: datetime.datetime) -> "list[tuple[datetime.datetime, bool]]":
        return [(local, False) for local in locals_]

    # the review's interval: a week onto the night the clocks skip 02:00 to 02:59, refused; two weeks, both its
    # dates in summer time, kept; no move, and no change of clocks, kept
    review = [row(at(2024, 3, 3, 1, 55), at(2024, 3, 3, 2, 5))]
    assert not safe(review, 7) and safe(review, 14) and safe(review, 0) and safe(review, 7, ruled=())
    # a date alone landing in the skipped hour: refused; one before it, and one after it, kept with its clock
    assert not safe([row(at(2024, 3, 3, 2, 30))], 7, ("start",), ("start",))
    assert safe([row(at(2024, 3, 3, 1, 30))], 7, ("start",), ("start",))
    assert safe([row(at(2024, 3, 3, 3, 30))], 7, ("start",), ("start",))
    # a stay of two days the change would fall inside: refused (an hour lost); moved past it whole, kept
    stay = [row(at(2024, 3, 2, 20, 0), at(2024, 3, 4, 20, 0))]
    assert not safe(stay, 7) and safe(stay, 14)
    # two visits of one night, two hours apart, the change would part: refused; visits three weeks apart, kept
    assert not safe([row(at(2024, 3, 3, 1, 30)), row(at(2024, 3, 3, 3, 30))], 7, ("start",), ("start",))
    assert safe([row(at(2024, 3, 3, 9, 0)), row(at(2024, 3, 24, 9, 0))], 7, ("start",), ("start",))
    # twenty minutes across the hour the clocks repeat (01:50 summer time to 01:10 standard time), moved a week off
    # it: refused (it would end before it begins)
    assert not safe([[(at(2024, 11, 3, 1, 50), False), (at(2024, 11, 3, 1, 10), True)]], -7)
    # a column no change of clocks rules beside one that does: a move across the change refused, one across none kept
    assert not safe([row(at(2024, 3, 3, 9, 0), at(2024, 3, 3, 9, 30))], 14, ruled=("start",))
    assert safe([row(at(2024, 2, 4, 9, 0), at(2024, 2, 4, 9, 30))], 7, ruled=("start",))


def test_the_hold_takes_no_move_its_check_refuses() -> None:
    """`inside_dates._persons_months_held` asking of each move whether it keeps every clock and interval (`_Clocked`;
    release 40f's outside review, item 4): a move refused is never taken, in any of its passes -- a person moved
    inside its room first, the moves of a few weeks, the far moves, the persons of one date left last. Every row here
    begins at 01:30 and ends at 03:30 on the night of 10 March 2024 the clocks skip an hour (an hour apart as
    instants): any move within the year parts the two by the change, so every move is refused."""
    assert _EASTERN is not None
    start, end = _eastern(datetime.datetime(2024, 3, 10, 1, 30)), _eastern(datetime.datetime(2024, 3, 10, 3, 30))
    assert (end[0] - start[0]) * 86400 * _TICKS + end[1] - start[1] == 3600 * _TICKS
    groups: "list[list[int]]" = [[person] for person in range(40)]
    groups += [[40 + 3 * person, 41 + 3 * person, 42 + 3 * person] for person in range(40)]
    rows = 40 + 3 * 40
    moments = {"start": ([start[0]] * rows, [start[1]] * rows), "end": ([end[0]] * rows, [end[1]] * rows)}
    # half the dates asked of December, nine months on: past the moves of a few weeks
    targets = [_key("2024-03") * 2] * (rows // 2) + [_key("2024-12") * 2] * (rows - rows // 2)
    # the first person's room starts a week on: it stands outside it; no room reaches the next year's change
    rooms = [(7, 300)] + [(-300, 300)] * (len(groups) - 1)
    free = inside_dates._persons_months_held(moments["start"][0], groups, targets, {}, moments["start"][1], None, rooms,
                                             True)
    assert free[0] >= 7 and len([move for move in free if move >= 26 * 7]) > 20
    assert len([at for at, group in enumerate(groups) if len(group) == 1 and free[group[0]] >= 26 * 7]) > 10
    clocked = inside_dates._Clocked(moments, ["start", "end"], {"start": _EASTERN, "end": _EASTERN}, groups, {})
    for at in range(len(groups)):
        for move in (-294, -7, 7, 14, 182, 238, 294):
            assert not inside_dates._allowed_move(clocked, at, move), (at, move)
    held = inside_dates._persons_months_held(moments["start"][0], groups, targets, {}, moments["start"][1], None, rooms,
                                             True, clocked)
    assert held == [0] * rows


def _stamped_stays(seed: int, persons: int) -> "dict[str, list[str]]":
    """Persons of four to eight visits in February to April 2024 (March three times as busy), each begun at a minute
    between 00:30 and 03:30 local time under the United States eastern clock (past the hour the clocks skip) and ended
    5 to 40 minutes later as an instant, each stamp written with the offset in force."""
    assert _EASTERN is not None
    draw = random.Random(seed)
    days: "list[datetime.date]" = []
    for month, weight in ((2, 1), (3, 3), (4, 1)):
        date = datetime.date(2024, month, 1)
        while date.month == month:
            days += [date] * weight
            date += datetime.timedelta(days=1)
    out: "dict[str, list[str]]" = {"pid": [], "start": [], "end": []}
    for person in range(persons):
        for day in sorted(draw.choice(days) for _visit in range(draw.randint(4, 8))):
            begun = datetime.datetime(day.year, day.month, day.day, 0, 30) + datetime.timedelta(
                minutes=draw.randrange(180))
            if not offset_rules.in_force(_EASTERN, int((begun - datetime.datetime(1970, 1, 1)).total_seconds())):
                begun += datetime.timedelta(hours=1)
            day_of, tick = _eastern(begun)
            for name, minutes in (("start", 0), ("end", draw.randint(5, 40))):
                instant = day_of * 86400 + tick // _TICKS + minutes * 60
                offset = offset_rules.offset_at(_EASTERN, instant)
                local = datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=instant + offset)
                out[name] += [local.isoformat() + offset_rules.offset_text(offset)]
            out["pid"] += [f"P{person:05d}"]
    return out


def test_the_writer_keeps_every_interval_and_clock_across_a_change_of_clocks() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 4, through the writer the generate step calls (`write_dates`): a timeline of
    stamps under the United States eastern clock begun between 00:30 and 03:30 local time, each with an end chained to
    it some minutes later, whose months the hold moves its persons toward. Against the twin drawn without the hold
    (the same zone and seed), the held twin's rows each keep the length of their interval to the second and the local
    clock of both their stamps: before the fix two dozen intervals of 12,000 rows lost or gained an hour (an end
    reversed and then set at its start among them) and some ninety local clocks moved."""
    real = _stamped_stays(1, 2000)
    rows = len(real["pid"])
    zone = inside_dates.build_zone(real, "pid", {"start": "iso-datetime", "end": "iso-datetime"}, ("pid",), True)
    assert zone["columns"]["end"]["chain"] is not None and zone["timeline"]["column"] == "start"
    written = {}
    for held in (False, True):
        written[held] = inside_dates.write_dates(zone, rows, people=real["pid"], seed=1, months=dict(real),
                                                 months_held=frozenset(),
                                                 months_calendar=frozenset({"start"}) if held else None)
    moved = 0
    for row in range(rows):
        lengths = [datetime.datetime.fromisoformat(written[held]["end"][row])
                   - datetime.datetime.fromisoformat(written[held]["start"][row]) for held in (False, True)]
        assert lengths[0] == lengths[1], (row, [written[held]["start"][row] for held in (False, True)],
                                          [written[held]["end"][row] for held in (False, True)])
        for name in ("start", "end"):
            assert written[False][name][row][11:19] == written[True][name][row][11:19], (row, name)
        moved += 1 if written[False]["start"][row][:10] != written[True]["start"][row][:10] else 0
    assert moved > rows // 4
    # ...and the months move toward the real ones (March three times as busy)
    real_months = _months(real["start"])
    drawn, held_months = _months(written[False]["start"]), _months(written[True]["start"])
    assert _mean_off(real_months, held_months) < 0.5 * _mean_off(real_months, drawn)


def test_a_month_the_calendars_rounding_left_at_nought_keeps_its_block() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 5. 999,999 dates cycling through 1 to 7 January 2024 and one on 1 December,
    50,000 persons of 20 rows: the calendar's rounding gives January every millionth and December none, and the census
    pools December (one person's) with January. The writer dealt only the months of a share above nought and refused
    that block as outside the calendar (`DatesError`), so the generate step kept none of the zone's date columns. A
    block lies inside its column's months when it lies inside the calendar's years: every date goes to January."""
    january, december = _key("2024-01"), _key("2024-12")
    first = (datetime.date(2024, 1, 1) - datetime.date(1970, 1, 1)).days
    week = [first + date for date in range(7)]
    last = (datetime.date(2024, 12, 1) - datetime.date(1970, 1, 1)).days
    days = [week[row % 7] for row in range(999_999)] + [last]
    persons = list(range(50_000))
    cache: "dict[int, tuple[int, int, int]]" = {}
    calendar = json.loads(json.dumps(inside_dates._calendar(days, cache, [persons[row // 20] for row in range(10 ** 6)])))
    assert calendar["years"] == [2024] and sum(calendar["cells"][0][0:7]) == 10 ** 6
    assert sum(calendar["cells"][0][77:84]) == 0
    moments = [(0, 0, day) for day in week]
    by_person = {f"P{person:05d}": [moments[(person * 20 + row) % 7] for row in range(20)] for person in persons}
    by_person["P49999"][19] = (0, 0, last)
    blocks = inside_dates._month_blocks(by_person, 11, cache)
    assert blocks == [[january, december, january]]
    bins = inside_dates._calendar_bins(calendar, 10 ** 6, blocks)
    assert len(bins) == 10 ** 6 and set(bins) == {january * 2}
    # ...and a month a year before the calendar's first share, its year all nought, pooled with that first month
    before = {"years": [2023, 2024], "cells": [[0] * 84, [100] * 7 + [0] * 77]}
    bins = inside_dates._calendar_bins(before, 700, [[_key("2023-12"), january, january]])
    assert len(bins) == 700 and set(bins) == {january * 2}
    # ...and a block whose month held alone is one the rounding left at nought takes its dates there
    bins = inside_dates._calendar_bins(before, 700, [[january, _key("2024-02"), _key("2024-02")]])
    assert len(bins) == 700 and set(bins) == {_key("2024-02") * 2}
    # ...while a block outside the calendar's years, or a calendar of years no reader reads, is still refused
    for calendar_of, block in ((before, [_key("2022-12"), january, january]),
                               ({"years": [2023, 100_000], "cells": [[10] * 84, [0] * 84]},
                                [_key("2023-01"), 100_000 * 12, -1])):
        with pytest.raises(inside_dates.DatesError, match="damaged"):
            inside_dates._calendar_bins(calendar_of, 1000, [block])


def test_a_births_years_and_its_months_alone_count_people_by_the_key_rule() -> None:
    """RELEASE 40F'S OUTSIDE REVIEW, ITEM 3, READ ACROSS THE DATES ZONE: its two other floors of people -- a birth's
    years (`_birth_entry`) and a column's dates known to the month alone (`_month_only_entry`, lane DATES) -- counted a
    person key as written, so one patient keyed `Q1`, `Q01`, ... on twenty rows held its birth year 2005 alone as
    twenty people, and its dates known to the month alone, May 2005, as twenty people: the zone kept that patient's
    year, and its month and year, for the twin to write. Both count their people by the key rule
    (`inside_dates._persons_by_the_key_rule`): 2005 is pooled with 1999, and the month alone is kept for no column."""
    draw = random.Random(7)
    table: "dict[str, list[str]]" = {"pid": [], "visit": [], "dob": [], "onset": []}
    for patient in range(1000):
        born = datetime.date(1950 + patient % 50, 1 + draw.randrange(12), 1 + draw.randrange(28))
        for _visit in range(20):
            table["pid"] += [f"P{patient + 1:04d}"]
            table["visit"] += [(datetime.date(2024, 1, 1) + datetime.timedelta(days=draw.randrange(300))).isoformat()]
            table["dob"] += [born.isoformat()]
            table["onset"] += [(datetime.date(2023, 1, 1) + datetime.timedelta(days=draw.randrange(300))).isoformat()]
    for zeros in range(20):
        table["pid"] += ["Q" + "0" * zeros + "1"]
        table["visit"] += [(datetime.date(2024, 1, 1) + datetime.timedelta(days=draw.randrange(300))).isoformat()]
        table["dob"] += ["2005-06-15"]
        table["onset"] += ["05/2005"]
    gathered = inside_dates.census("pid", {"visit": "iso-date", "onset": "iso-date"}, ("pid",), True, (),
                                   {"dob": inside_dates.Reading("text", "iso-date")}, None, 11, ("onset",))
    for name, cells in table.items():
        inside_dates.take_column(gathered, name, cells)
    assert gathered.months_only["onset"]["years"] == [2005] * 20
    zone = json.loads(json.dumps(inside_dates.zone_of(gathered)))
    births = zone["births"]["columns"]["dob"]
    assert births["persons"] == 1001 and births["years"][-1][:2] == [1999, 2005], births["years"][-3:]
    assert "onset" not in (zone["partial"] if "partial" in zone else {})
    # ...while eleven patients of eleven keys keep their months alone, and their year
    for patient in range(11):
        table["pid"][20000 + patient] = f"Q{patient}"
    gathered = inside_dates.census("pid", {"visit": "iso-date", "onset": "iso-date"}, ("pid",), True, (),
                                   {"dob": inside_dates.Reading("text", "iso-date")}, None, 11, ("onset",))
    for name, cells in table.items():
        inside_dates.take_column(gathered, name, cells)
    assert inside_dates.zone_of(gathered)["partial"]["onset"]["years"] == [[2005, 2005, 11]]


def test_a_stray_first_or_last_month_of_a_large_table_keeps_the_zone() -> None:
    """THE STATISTICS LENS OF RELEASE 40F'S REVIEW, ONE FAMILY WITH THE OUTSIDE REVIEW'S ITEM 5: 50,000 patients of 8
    visits over 2015-2024 and two stray visits, one on 15 March 2009 (before the extract) and one on 15 June 2026 (a
    future appointment) -- 400,002 rows. Each stray month's seven cells round to nought per million, the census pools
    it with the extract's first or last month, and the writer refused that block as outside the column's months
    (`DatesError`): the generate step kept none of the zone's date columns. The block lies inside the calendar's years,
    so its dates go to the month held alone and the stray months get none."""
    draw = random.Random(400_001)
    first = datetime.date(2015, 1, 1)
    span = (datetime.date(2024, 12, 31) - first).days + 1
    table: "dict[str, list[str]]" = {"pid": [], "visit": []}
    for patient in range(50_000):
        for day in sorted(first + datetime.timedelta(days=draw.randrange(span)) for _visit in range(8)):
            table["pid"] += [f"P{patient + 1:05d}"]
            table["visit"] += [day.isoformat()]
    for key, stray in (("S00001", "2009-03-15"), ("S00002", "2026-06-15")):
        table["pid"] += [key]
        table["visit"] += [stray]
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True)))
    del table
    calendar = zone["columns"]["visit"]["calendar"]
    years = calendar["years"]
    for year, month in ((2009, 3), (2026, 6)):
        assert sum(calendar["cells"][years.index(year)][(month - 1) * 7:month * 7]) == 0
    blocks = zone["timeline"]["month_blocks"]
    assert blocks[0][:2] == [_key("2009-03"), _key("2015-01")] and blocks[0][2] == _key("2015-01"), blocks
    assert blocks[-1][1] == _key("2026-06") and blocks[-1][2] == blocks[-1][0], blocks
    assert inside_dates.timeline_held(zone) == "visit"
    dealt = collections.Counter(bin_ // 2 for bin_ in inside_dates._calendar_bins(calendar, 400_002, blocks))
    assert sum(dealt.values()) == 400_002
    assert dealt[_key("2009-03")] == 0 and dealt[_key("2026-06")] == 0
    assert dealt[_key("2015-01")] > 0 and dealt[blocks[-1][2]] > 0


# -- the spellings the person declared to mean nothing (lane FIX-B's carry 6.3) -----------------------------------------


def test_a_declared_spelling_of_nobody_is_the_one_unknown_person_of_a_month() -> None:
    """LANE FIX-B'S CARRY 6.3. A spelling of nothing the person DECLARED (`--missing-value UNKNOWN`) in the patient
    column was a holder of its own in the floor's census of the months, beside the one unknown person every row naming
    nobody is: the census was not handed the declared spellings, which the description's key rule reads as nobody
    (`profile.subject_keys`'s ``absent``). Nine patients, rows keyed `UNKNOWN` (in three spellings, one person by the
    key rule) and empty rows in December were eleven holders, and December was held alone. The census now takes the
    declared spellings (`inside_dates.census`'s ``absent``): ten holders, under the floor, pooled."""
    november, december = _key("2024-11"), _key("2024-12")
    table = _patients_then([f"Q{patient}" for patient in range(9)] + ["UNKNOWN", "Unknown", " unknown", "", ""])
    undeclared = inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True)
    assert undeclared["timeline"]["month_blocks"] == []
    declared = inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True, absent=("unknown",))
    assert declared["timeline"]["month_blocks"] == [[november, december, november]]
    # ...a declared spelling no cell writes changes nothing, and a patient's key is never read as one
    assert inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid",), True,
                                   absent=("missing",))["timeline"]["month_blocks"] == []
    assert inside_dates._census_holder("Q1", frozenset({"unknown"})) == "q1"
    assert inside_dates._census_holder("UNKNOWN", frozenset({"unknown"})) == ""
    # ...and with one patient more, eleven holders: December held alone
    ten = _patients_then([f"Q{patient}" for patient in range(10)] + ["UNKNOWN", "", ""])
    assert inside_dates.build_zone(ten, "pid", {"visit": "iso-date"}, ("pid",), True,
                                   absent=("UNKNOWN",))["timeline"]["month_blocks"] == []


def test_the_profile_command_hands_the_declared_spellings_to_the_census(
        tmp_path: "pathlib.Path", monkeypatch: pytest.MonkeyPatch) -> None:
    """LANE FIX-B'S CARRY 6.3, THROUGH THE SHIPPED COMMAND: `synthtwin profile --missing-value UNKNOWN` writes an inside
    record whose census of months reads `UNKNOWN` as nobody, so the December nine patients, `UNKNOWN` and empty rows
    hold is pooled with November (`cli._inside_record_written` hands the run's declared spellings to
    `inside_dates.census`). Handed nothing, the record held December alone."""
    import contextlib

    from synthtwin import cli

    def places() -> inside.Places:
        return inside.Places(pathlib.Path(installation.data_folder(), inside.FOLDER), (), (), installation.system_name())

    monkeypatch.setattr(inside, "default_places", places)
    table = _patients_then([f"Q{patient}" for patient in range(9)] + ["UNKNOWN", "UNKNOWN", "", ""])
    path = tmp_path / "visits.csv"
    path.write_text("pid,visit\n" + "".join(f"{key},{day}\n" for key, day in zip(table["pid"], table["visit"])),
                    encoding="utf-8", newline="")
    out = tmp_path / "out"
    out.mkdir()
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = cli.main(["profile", f"{path}", "--out-dir", f"{out}", "--replace", "--person", "pid",
                         "--missing-value", "UNKNOWN"])
    assert code == 0, said.getvalue()[-3000:]
    record = cli._inside_record_at(out / "visits-profile.json", places().private)
    assert record.is_file(), said.getvalue()[-3000:]
    dates = typing.cast("dict[str, typing.Any]", inside.load_record(record)["zones"])["dates"]
    assert dates["timeline"]["month_blocks"] == [[_key("2024-11"), _key("2024-12"), _key("2024-11")]]


_LONDON = offset_rules.parsed_rule("eu +00:00")


def _eu_stamped(year: int) -> "dict[str, list[str]]":
    """Release 40f's second outside review, item 2: 1,000 patients of 20 dates each, every one at 00:30 local time
    under the clock `eu +00:00` (summer time +01:00 from the last Sunday of March to the last Sunday of October), 50
    patients' in August and 950's in October, each patient's days a sorted sample of 20 of its month's days drawn by
    Random(140), each stamp written with the offset in force."""
    assert _LONDON is not None
    draw = random.Random(140)
    out: "dict[str, list[str]]" = {"pid": [], "visit": []}
    for patient in range(1000):
        month = 8 if patient < 50 else 10
        for day in sorted(draw.sample(range(1, 32), 20)):
            local = datetime.datetime(year, month, day, 0, 30)
            wall = int((local - datetime.datetime(1970, 1, 1)).total_seconds())
            out["pid"] += [f"P{patient:04d}"]
            out["visit"] += [local.isoformat() + offset_rules.offset_text(offset_rules.in_force(_LONDON, wall)[0])]
    return out


def test_a_move_lands_inside_its_columns_room_so_no_clock_is_moved_after_it() -> None:
    """RELEASE 40F'S SECOND OUTSIDE REVIEW, ITEM 2. A date of 00:30 in summer time (23:30 the evening before in
    universal time) moved by weeks into winter time keeps its 00:30, so its instant lands a day further than its days
    moved alone: the bounds the moves are drawn from (`_room_of`, in days before that change) let it land a day past
    its column's last day, and the writer's last pass (`_kept_inside`) brought it back by whole days of universal time
    -- 00:30 written 01:30. On the review's table 13 to 56 clocks moved so (by the year); the review read 113. A move
    is now taken only where every date's ACTUAL landing lies in its column's room (`_clock_safe`'s ``rooms``), so the
    twin with the hold writes every clock as the twin without it does."""
    for year in (2023, 2024):
        table = _eu_stamped(year)
        rows = len(table["pid"])
        zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {"visit": "iso-datetime"}, ("pid",), True)))
        assert inside_dates.timeline_held(zone) == "visit"
        written = {}
        for held in (False, True):
            written[held] = inside_dates.write_dates(zone, rows, people=table["pid"], seed=0,
                                                     months={"visit": table["visit"]}, months_held=frozenset(),
                                                     months_calendar=frozenset({"visit"}) if held else None)["visit"]
        moved = [row for row in range(rows) if written[False][row][:10] != written[True][row][:10]]
        assert len(moved) > 1000, len(moved)
        assert [row for row in range(rows) if written[False][row][11:19] != written[True][row][11:19]] == [], year


def test_the_clock_check_reads_where_a_date_actually_lands() -> None:
    """`inside_dates._clock_safe` with the rooms the writer's last pass holds (release 40f's second outside review,
    item 2): 00:30 summer time on 24 October 2024 (23:30 universal time, the 23rd) moved a week lands at 00:30 winter
    time on the 31st -- 00:30 universal time, the 31st: inside a room ending on 31 October; moved so as to land on 1
    November, past it, refused; and kept where the room runs on."""
    assert _LONDON is not None
    local = datetime.datetime(2024, 10, 24, 0, 30)
    wall = int((local - datetime.datetime(1970, 1, 1)).total_seconds())
    at = wall - offset_rules.in_force(_LONDON, wall)[0]
    moments = {"visit": ([at // 86400], [(at % 86400) * _TICKS])}
    clocks = {"visit": _LONDON}
    october = ((datetime.date(2024, 7, 1) - datetime.date(1970, 1, 1)).days,
               (datetime.date(2024, 10, 31) - datetime.date(1970, 1, 1)).days)
    # a week on: 31 October 00:30 winter time, the room's last day in universal time
    assert inside_dates._clock_safe(moments, ["visit"], clocks, [0], 7, {}, {"visit": october})
    # eight days on (the move the bounds allowed, counted in days before the change): 1 November, past the room
    moments_late = {"visit": ([at // 86400 + 1], [(at % 86400) * _TICKS])}
    assert not inside_dates._clock_safe(moments_late, ["visit"], clocks, [0], 7, {}, {"visit": october})
    # ...kept where the room runs into November, and where no room is asked
    november = (october[0], october[1] + 30)
    assert inside_dates._clock_safe(moments_late, ["visit"], clocks, [0], 7, {}, {"visit": november})
    assert inside_dates._clock_safe(moments_late, ["visit"], clocks, [0], 7, {})
