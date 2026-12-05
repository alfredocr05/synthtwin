"""Gate file of lane STATS-G: a quantile grid's two ends in the inside record's dates zone.

THE CLASS. The dates zone keeps each gap's distribution as a quantile function on a fixed number of points
(`inside_dates._grid`), and the writer draws its nearest point, so each end of the grid stands for the half cell beside
it -- a quarter of a cell's share of the values on average. The ends held the sample's least and greatest values, far
past that half cell's own middle on a long tail: a gap of minutes drawn from a 201-point cell carried the column's
longest gap once in 400 draws where the real rows hold it once in tens of thousands. On the battery's charting table
the hand-typed rows were entered 11.55 to 11.67 minutes after charting on average in the twin, against a real 11.44
(two to four of the estimate's standard errors at 100,000 rows; family F2's mean lag failed on one twin of two).

`inside_dates._grid` now takes each end at the order statistic a quarter of a cell inside the sample's own, and leaves
a sample too small for a quarter of a cell to hold a whole value as it was.

WHAT IT HOLDS, each red on its mutant (`GRID_ENDS_INSIDE` off, lane STATS-G's report):

* The ends of a grid of 10,000 values on 201 points are the 13th least and the 13th greatest; a grid of 500 values
  keeps its least and greatest.
* The charting table's hand-typed rows, drawn by the dates zone alone at 100,000 rows, are entered within 0.1 minute
  of the real mean lag over two draws.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import datetime
import io

import reliability_tables as T
from synthtwin import inside_dates


def test_a_grid_s_ends_stand_a_quarter_of_a_cell_inside_its_sample() -> None:
    values = list(range(10000))
    grid = inside_dates._grid(list(reversed(values)), 201)
    assert grid[0] == 12 and grid[200] == 9987, (grid[0], grid[200])
    assert grid[100] == 4999, grid[100]
    small = inside_dates._grid(list(range(500)), 201)
    assert small[0] == 0 and small[200] == 499, (small[0], small[200])


def _mean_hand_lag(charted: "list[str]", entered: "list[str]", device: "list[str]") -> float:
    lags = []
    for one, two, flag in zip(charted, entered, device):
        if flag == "Y" or not one or not two:
            continue
        lags += [(datetime.datetime.fromisoformat(two) - datetime.datetime.fromisoformat(one)).total_seconds() / 60]
    return sum(lags) / len(lags)


def test_hand_typed_rows_are_entered_as_late_as_the_real_ones() -> None:
    rows = list(csv.reader(io.StringIO(T.text("T3", 100000, 1))))
    columns = {name: [row[i] for row in rows[1:]] for i, name in enumerate(rows[0])}
    person = T.PERSON["T3"]
    kept = {name: columns[name] for name in (person, "charted_at", "entered_at", "device", "item")}
    zone = inside_dates.build_zone(kept, person)
    real = _mean_hand_lag(columns["charted_at"], columns["entered_at"], columns["device"])
    given = {"device": columns["device"], "item": columns["item"]}
    drawn = []
    for seed in (0, 1):
        written = inside_dates.write_dates(zone, len(columns[person]), people=columns[person], given=given, seed=seed)
        drawn += [_mean_hand_lag(written["charted_at"], written["entered_at"], columns["device"])]
    mean = sum(drawn) / len(drawn)
    assert abs(mean - real) <= 0.1, (drawn, real)
