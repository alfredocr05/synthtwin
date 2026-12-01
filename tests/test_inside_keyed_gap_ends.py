"""Gate file of lane STATS-G: the keyed zone's gap grids keep their end cells' mean.

THE CLASS. The keyed zone moves a long table's later clock to its key level's gap after the anchor (lane IN-4b, item
6), drawn from a quantile function of `inside_keyed.GAP_GRID` points read between the two points around its share
(`inside_keyed._gap_at`): the last cell stands for its gaps by the mean of its two ends, and the top end was the largest
gap seen, far past that cell's own mean on a long tail. The battery's charting table's hand-typed rows were entered
11.48 to 11.62 minutes after charting on the four shipped twins at 100,000 rows against a real 11.44 (family F2's mean
lag failed on one twin); read on the keyed zone alone the levels' grids gave 11.36 to 11.63 against real 11.30 to 11.54
by level. `inside_keyed._gap_grid` now sets each end to the value that gives its cell the mean of the real gaps it
covers, held between the inner point and the sample's own end (the keyed zone alone: every level within 0.03 of its
real mean lag).

WHAT IT HOLDS, each red on its mutant (`GAP_ENDS_MEAN` off, lane STATS-G's report):

* A grid of 40,000 gaps of an exponential's tail (mean 12 minutes, whole minutes) read as the writer reads it keeps
  the sample's mean within 0.03 minutes; its ends stay inside the sample's own.
* A grid of fewer than 2 (GAP_GRID - 1) gaps is the sample's quantiles as before, its ends the sample's own.

Every sample here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import random

from synthtwin import inside_keyed


def _read_mean(grid: "list[int]") -> float:
    count = 20000
    return sum(inside_keyed._gap_at(grid, (k + 0.5) / count) for k in range(count)) / count


def test_a_gap_grid_read_as_the_writer_reads_it_keeps_its_gaps_mean() -> None:
    draw = random.Random(11)
    gaps = [int(draw.expovariate(1.0 / 12.0)) for _gap in range(40000)]
    grid = inside_keyed._gap_grid(gaps)
    mean = sum(gaps) / len(gaps)
    assert abs(_read_mean(grid) - mean) <= 0.03, (_read_mean(grid), mean)
    assert min(gaps) <= grid[0] <= grid[1] and grid[-2] <= grid[-1] <= max(gaps), (grid[:2], grid[-2:], max(gaps))


def test_a_small_sample_keeps_its_own_ends() -> None:
    gaps = list(range(297)) + [500, 600, 10000]
    grid = inside_keyed._gap_grid(gaps)
    assert grid[0] == 0 and grid[-1] == 10000, (grid[0], grid[-1])
