"""Gate file of lane STATS-G: a timeline of minutes drawn within the span its persons' starts give it.

THE CLASS. The dates zone draws a person's later moments gap by gap from its first, each gap from its band's gaps
after the previous moment's four-hour block of the day. A person whose moments fill a window -- the battery's
medication orders, each person's orders spread over five days from a daytime start -- then had later moments that did
not know where the window ends: at 100,000 rows the persons' last orders fell at night 0.371 to 0.375 of the time
against a real 0.344, and every order 0.367 to 0.369 against 0.373 (the night share of family F8 failed on both twins,
3.9 and 5.5 of its standard errors short). Two more parts of the same class: the stretch that matched a person's span
to its band's moved its gaps by whole days only (`inside_dates._kept_on_weekdays`), which cannot shorten a gap of hours,
so persons of many orders spanned up to 257 hours where no real person spans 120; and every person's first order was
drawn from one clock, where a person of many orders starts by day (at night 0.16 of persons of twenty orders or more,
0.37 of persons of one) -- the twin's first orders stood at 0.32 to 0.34 in every band.

`inside_dates._span_grids` keeps each band's spans again by the four-hour block of the day its persons start in, the
writer scales a person's drawn moments onto the span its band's persons starting in that block span at the place its
own sum of gaps takes (`inside_dates._scaled_onto`), keeping each moment's minute and second of the hour, and
`inside_dates._first_clock_entry` keeps the first moments' clock by band where no label column moves it.

WHAT IT HOLDS, each red on its mutant (lane STATS-G's report):

* The orders' share at night over every row within 0.0025 of the real one over two draws at 100,000 rows, the
  persons' last orders' within 0.01, the first orders' of persons of twenty or more within 0.05 (mutants: the span
  read by the band alone; the drawn moments stretched as before; the band's clock not read by the writer).
* No twin person spans an hour longer than the longest real person (mutant: the drawn moments stretched as before).
* A scaled moment keeps the minute and the second of the hour its draw gave it (mutant: the scaled moment kept as it
  falls), so a census heaping minutes on five-minute marks keeps its heaps.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import functools
import io

import reliability_tables as T
from synthtwin import inside_dates

_HOUR = 3600
_PERSON = T.PERSON["T5"]


def _columns(text: str) -> "dict[str, list[str]]":
    rows = list(csv.reader(io.StringIO(text)))
    return {name: [row[i] for row in rows[1:]] for i, name in enumerate(rows[0])}


@functools.lru_cache(maxsize=1)
def _orders() -> "tuple[dict[str, list[str]], dict[str, object]]":
    columns = _columns(T.text("T5", 100000, 1))
    kept = {name: columns[name] for name in (_PERSON, "ordered_at", "given_at", "drug", "route", "action")}
    return kept, inside_dates.build_zone(kept, _PERSON)


def _moments(people: "list[str]", cells: "list[str]", reading: "inside_dates.Reading") -> "dict[str, list[int]]":
    """Each person's moments in seconds from 1970, in order."""
    by: "dict[str, list[int]]" = {}
    for person, cell in zip(people, cells):
        moment = inside_dates.moment_of(cell, reading)
        if moment is not None:
            by.setdefault(person, []).append(moment[0] * 86400 + max(0, moment[1]))
    return {person: sorted(seconds) for person, seconds in by.items()}


def _night(second: int) -> bool:
    hour = (second % 86400) // _HOUR
    return hour < 7 or hour >= 22


def _shares(by: "dict[str, list[int]]") -> "tuple[float, float, float, float]":
    """Every row's share at night, the persons' last moments', the first moments' of persons of twenty or more, and
    the longest span in seconds."""
    every = [_night(second) for moments in by.values() for second in moments]
    last = [_night(moments[-1]) for moments in by.values() if len(moments) > 1]
    many = [_night(moments[0]) for moments in by.values() if len(moments) >= 20]
    longest = max(moments[-1] - moments[0] for moments in by.values())
    return sum(every) / len(every), sum(last) / len(last), sum(many) / len(many), float(longest)


def _real_and_drawn() -> "tuple[tuple[float, float, float, float], list[tuple[float, float, float, float]]]":
    columns, zone = _orders()
    entry = zone["columns"]["ordered_at"]  # type: ignore[index]
    reading = inside_dates.Reading(entry["reading"]["kind"], entry["reading"]["member"])
    people = columns[_PERSON]
    real = _shares(_moments(people, columns["ordered_at"], reading))
    given = {name: columns[name] for name in ("drug", "route", "action")}
    drawn = []
    for seed in (0, 1):
        cells = inside_dates.write_dates(zone, len(people), people=people, given=given, seed=seed)["ordered_at"]
        drawn += [_shares(_moments(people, cells, reading))]
    return real, drawn


def test_the_orders_at_night_follow_the_window_each_person_fills() -> None:
    real, drawn = _real_and_drawn()
    every = sum(one[0] for one in drawn) / len(drawn)
    last = sum(one[1] for one in drawn) / len(drawn)
    many = sum(one[2] for one in drawn) / len(drawn)
    assert abs(every - real[0]) <= 0.0025, (every, real[0])
    assert abs(last - real[1]) <= 0.01, (last, real[1])
    assert abs(many - real[2]) <= 0.05, (many, real[2])


def test_no_person_spans_longer_than_the_longest_real_one() -> None:
    real, drawn = _real_and_drawn()
    for one in drawn:
        assert one[3] <= real[3] + _HOUR, (one[3] / _HOUR, real[3] / _HOUR)


def test_a_scaled_moment_keeps_its_minute_and_second_of_the_hour() -> None:
    columns, zone = _orders()
    entry = zone["columns"]["ordered_at"]  # type: ignore[index]
    reading = inside_dates.Reading(entry["reading"]["kind"], entry["reading"]["member"])
    people = columns[_PERSON][:20000]
    given = {name: columns[name][:20000] for name in ("drug", "route", "action")}
    matched = inside_dates.write_dates(zone, len(people), people=people, given=given, seed=0)["ordered_at"]
    timeline = zone["timeline"]  # type: ignore[index]
    held = timeline["span_grids"]
    try:
        timeline["span_grids"] = {}
        plain = inside_dates.write_dates(zone, len(people), people=people, given=given, seed=0)["ordered_at"]
    finally:
        timeline["span_grids"] = held
    moved = [(one, other) for one, other in zip(matched, plain) if one != other]
    assert len(moved) > 1000, len(moved)
    for one, other in moved:
        at_one, at_other = inside_dates.moment_of(one, reading), inside_dates.moment_of(other, reading)
        assert at_one is not None and at_other is not None
        assert at_one[1] % _HOUR == at_other[1] % _HOUR, (one, other)
