"""Gate file of lane STATS-G: a person's span read among the persons of about its own number of dates.

THE CLASS. The dates zone's writer matches a person's span to its band's (lane STATS-D): it reads the place its own
sum of drawn gaps takes among a reference of its band's sums, and takes the band's real span at that place. The bands
are wide (two, three, four, five to six, seven to nine, ten to nineteen, twenty to forty-nine, fifty or more dates), and
a person's sum of gaps grows with its number of dates, so inside a band the persons of more dates took the longer
spans even where the real ones do not: on the battery's charting table (each person's rows spread over a stay of 12
to 96 hours whatever their number) the twin's rows stood 25.0 to 25.8 hours after their person's first on average
against a real 23.75 at 100,000 rows -- family F7's heart-rate trend over the hours read on that time axis.

`inside_dates._count_groups` cuts the persons' numbers of dates into runs from the least up that each hold thirty
persons or more, `inside_dates._span_grids` keeps each run's spans, and the writer reads a person's place among the
reference persons of its own run and takes that run's span there (a timeline of minutes moved by its start's block as
its band's spans move by it).

WHAT IT HOLDS, each red on its mutant (`SPANS_BY_COUNT` off, lane STATS-G's report):

* The runs of numbers of dates each hold thirty persons or more, a last run short of them joined to the one before,
  and there are never more than about `COUNT_RUNS_MOST` of them (mutant: a run closed at thirty persons alone).
* The charting table's rows, drawn by the dates zone alone at 100,000 rows, stand within half an hour of the real
  mean time from their person's first row over two draws.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import datetime
import io

import reliability_tables as T
from synthtwin import inside_dates


def test_the_runs_of_numbers_of_dates_each_hold_thirty_persons() -> None:
    counts = [1] * 50 + [2] * 40 + [3] * 10 + [4] * 25 + [5] * 5 + [7] * 31 + [9] * 3
    groups = inside_dates._count_groups(counts)
    assert groups == [2, 3, 5], groups  # 2 (40), 3-4 (35), 5-7 (36), 9 (3) joined to the run before
    assert inside_dates._count_group(groups, 6) == 5 and inside_dates._count_group(groups, 9) == 5
    assert inside_dates._count_groups([1, 1, 2]) == [2]
    # ...and never more than about `COUNT_RUNS_MOST` runs: 100,000 persons of 2 to 1,001 dates, a hundred of each
    many = [2 + (k % 1000) for k in range(100000)]
    runs = inside_dates._count_groups(many)
    assert len(runs) <= inside_dates.COUNT_RUNS_MOST, len(runs)
    assert len(runs) >= inside_dates.COUNT_RUNS_MOST // 2, len(runs)


def _mean_hours_from_first(people: "list[str]", charted: "list[str]") -> float:
    by: "dict[str, list[datetime.datetime]]" = {}
    for person, cell in zip(people, charted):
        if cell:
            by.setdefault(person, []).append(datetime.datetime.fromisoformat(cell))
    hours = []
    for moments in by.values():
        first = min(moments)
        hours += [(moment - first).total_seconds() / 3600 for moment in moments]
    return sum(hours) / len(hours)


def test_charted_rows_stand_as_far_from_their_person_s_first_as_the_real_ones() -> None:
    rows = list(csv.reader(io.StringIO(T.text("T3", 100000, 1))))
    columns = {name: [row[i] for row in rows[1:]] for i, name in enumerate(rows[0])}
    person = T.PERSON["T3"]
    kept = {name: columns[name] for name in (person, "charted_at", "entered_at", "device", "item")}
    zone = inside_dates.build_zone(kept, person)
    real = _mean_hours_from_first(columns[person], columns["charted_at"])
    given = {"device": columns["device"], "item": columns["item"]}
    drawn = []
    for seed in (0, 1):
        written = inside_dates.write_dates(zone, len(columns[person]), people=columns[person], given=given, seed=seed)
        drawn += [_mean_hours_from_first(columns[person], written["charted_at"])]
    mean = sum(drawn) / len(drawn)
    assert abs(mean - real) <= 0.5, (drawn, real)
