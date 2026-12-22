"""Gate file of lane STATS-E: a tie of the dates zone is fitted on every row up to 200,000, its cells held once a spelling.

THE CLASS. A chained gap's tie and the columns it places were fitted on at most 8,000 rows spread over the table, so
their coefficients carried that sample's error into every twin alike. At 20,000 rows the analyses' own standard
errors hid it; at 100,000 they are smaller than it: on the battery's cases table the critical care's risk class read
0.47 and 0.43 against a real 0.61 (error 0.017) and the emergency's 1.00 and 1.03 against 0.81 on both twins. A tie
is now fitted on every row up to the relations zone's own 200,000 (`inside_dates.TIE_ROWS`); its sources' cells on
those rows hold each spelling once (`inside_dates.tie_cells`), so a column of labels or coarse numbers costs a
reference a row; a wide table's candidates are first screened on at most `TIE_SCREEN_ROWS` rows.

WHAT IT HOLDS, each clause red on its mutant (lane STATS-E's report):

* Every row up to 200,000 is a tie's row, and past it 200,000 rows spread evenly (mutant: the 8,000 rows again).
* A tie's cells are the column's cells, one text a spelling (mutant: each cell its own text again).
* A dependent's fit on every row of a table of 30,000 rows is the fit the ties make (mutant: the 8,000 rows again).

Machine-free: an invented table drawn here from a seed, read by the zone's own functions.
"""

from __future__ import annotations

from synthtwin import inside_dates
from test_inside_ties import _cases, _zone_and_sources


def test_every_row_up_to_two_hundred_thousand_is_a_tie_s_row() -> None:
    assert inside_dates.tie_rows(150_000) == list(range(150_000))
    rows = inside_dates.tie_rows(500_000)
    assert len(rows) == 200_000 and rows[0] == 0 and rows[-1] < 500_000
    assert len(set(rows)) == 200_000 and rows == sorted(rows)


def test_a_tie_s_cells_hold_each_spelling_once() -> None:
    cells = [f"level-{row % 3}" for row in range(30)]
    assert cells[0] is not cells[3]  # the premise: each cell its own text
    held = inside_dates.tie_cells(cells, list(range(0, 30, 2)))
    assert held == [cells[row] for row in range(0, 30, 2)]
    assert held[0] is held[3] and held[1] is held[4]


def test_a_dependent_is_fitted_on_every_row() -> None:
    table = _cases(30_000, 4)
    zone, gathered, sources = _zone_and_sources(table)
    assert len(sources[0].cells) == 30_000
    inside_dates.tie_chains(zone, gathered, inside_dates.tie_rows(30_000), sources)
    first = zone["columns"]["close"]["chain"]["tie"]  # type: ignore[index]
    zone_again, gathered_again, sources_again = _zone_and_sources(table)
    inside_dates.tie_chains(zone_again, gathered_again, list(range(30_000)), sources_again)
    again = zone_again["columns"]["close"]["chain"]["tie"]  # type: ignore[index]
    assert first == again
    critical = [one for one in first["dependents"] if one["column"] == "critical"]
    assert critical, first["dependents"]
